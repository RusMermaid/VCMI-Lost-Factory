// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
#ifdef ACTIONS
#include "clientsdl2/render/SDLImage.h"
#include "clientsdl2/render/ScalableImage.h"
#else
#include "client/renderSDL/SDLImage.h"
#include "client/renderSDL/ScalableImage.h"
#endif
#include "client/render/CBitmapHandler.h"
#include <SDL_surface.h>

// Exercise the real client loader and SDL renderer with the same colour mode
// as CreatureAnimation, independently of Capture and our Python decoder.
using SurfacePtr = std::unique_ptr<SDL_Surface, decltype(&SDL_FreeSurface)>;
static SurfacePtr surface()
{
    SurfacePtr result(SDL_CreateRGBSurfaceWithFormat(0, 450, 400, 32, SDL_PIXELFORMAT_ARGB8888),
                      &SDL_FreeSurface);
    check(result && result->pitch == 450 * 4, "SDL test canvas");
    return result;
}

static void saveRGBA(const SDL_Surface *src, const fs::path &name)
{
    SurfacePtr rgba(SDL_ConvertSurfaceFormat(const_cast<SDL_Surface *>(src), SDL_PIXELFORMAT_RGBA32, 0),
                    &SDL_FreeSurface);
    check(rgba && rgba->format->BytesPerPixel == 4 && rgba->pitch >= 4 * rgba->w, "surface conversion");
    std::ofstream file(name, std::ios::binary);
    for (int i = 0; i < rgba->h; ++i)
        file.write(reinterpret_cast<const char *>(rgba->pixels) + i * rgba->pitch, 4 * rgba->w);
    check(file.good(), "bitmap buffer write");
}

static void checkIcons(const CCreature *creature, const std::string &slug, const fs::path &directory)
{
    int count = 0;
    creature->registerIcons(
        [&](int index, int group, const std::string &list, const std::string &name)
        {
            const bool small = list == "CPRSMALL";
            check(index == creature->getIconIndex() && group == 0 && (small || list == "TWCRPORT"),
                  "icon registration");
            const auto expected = "devourer/" + slug + (small ? "-small.png" : "-large.png");
            check(name == expected, "icon path " + name + ", expected " + expected);
            SurfacePtr image(BitmapHandler::loadBitmap(ImagePath::builtin(name)), &SDL_FreeSurface);
            check(image && image->w == (small ? 32 : 58) && image->h == (small ? 32 : 64),
                  "native icon size " + name);
            if (small)
            {
                Uint32 key = 0;
                bool colorKey = SDL_GetColorKey(image.get(), &key) == 0;
                check((colorKey && !key) || image->format->Amask, "small icon transparency");
            }
            saveRGBA(image.get(), directory / (slug + (small ? "-small.rgba" : "-large.rgba")));
            count++;
        });
    check(count == 2, "portrait count");
    done(slug + " native TWCRPORT and CPRSMALL via BitmapHandler");
}

static void checkBlit(const CDefFile &file, size_t index, size_t group, const std::vector<ui8> &capture)
{
    auto im = std::make_shared<SDLImageShared>(&file, index, group);
    auto flipped = im->verticalFlip();
    auto r = surface(), l = surface();
    constexpr auto mode = EImageBlitMode::WITH_SHADOW_AND_SELECTION;
    ScalableImageParameters params(im->getPalette(), mode);
    for (bool selected : {false, true})
    {
        params.setOverlayColor(im->getPalette(), selected ? Colors::YELLOW : Colors::TRANSPARENCY, true);
        // ScalableImageParameters::addColors does integer division by 256 on
        // the overlay/shadow combination. This explains the 127 and 63.
        int alpha[] = {0, 64, 64, 128, 128, selected ? 255 : 0, selected ? 255 : 127, selected ? 255 : 63};
        for (int i = 0; i < 8; i++)
            check(params.palette->colors[i].a == alpha[i], "unexpected alpha at " + std::to_string(i));
        Uint32 ground = SDL_MapRGB(r->format, 164, 86, 41);
        SDL_FillRect(r.get(), nullptr, ground);
        SDL_FillRect(l.get(), nullptr, ground);
        im->draw(r.get(), params.palette, Point(0, 0), nullptr, Colors::WHITE_TRUE, 255, mode);
        flipped->draw(l.get(), params.palette, Point(0, 0), nullptr, Colors::WHITE_TRUE, 255, mode);
        const auto *right = static_cast<Uint32 *>(r->pixels);
        const auto *left = static_cast<Uint32 *>(l->pixels);
        int solid = 0, line = 0, shade = 0;
        for (int y = 0; y < 400; ++y)
            for (int x = 0; x < 450; ++x)
            {
                const auto at = 450 * y + x;
                const Uint32 pixel = right[at];
                if (pixel != left[450 * y + 449 - x])
                    throw std::logic_error("SDL flip mismatch");
                const unsigned int value = capture[768 + at];
                if (!value || (value == 5 && !selected))
                {
                    if (pixel != ground)
                        throw std::logic_error("opaque background or unselected outline");
                }
                else if (value >= 8)
                {
                    auto c = params.palette->colors[value];
                    if ((pixel & 0xffffffU) != (SDL_MapRGB(r->format, c.r, c.g, c.b) & 0xffffffU))
                        throw std::logic_error("SDL palette mismatch");
                    ++solid;
                }
                else if (value >= 5 && selected)
                {
                    if (pixel == ground)
                        throw std::logic_error("no selected outline");
                    ++line;
                }
                else
                {
                    if ((pixel & 0xffffffU) >= (ground & 0xffffffU))
                        throw std::logic_error("no shadow");
                    ++shade;
                }
            }
        check(solid > 0 && shade > 0 && (!selected || line > 0), "missing rendered layer");
    }
}
