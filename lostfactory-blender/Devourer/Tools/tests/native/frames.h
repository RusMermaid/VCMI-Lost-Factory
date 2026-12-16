// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
#include "lib/Point.h"
#include <fstream>
#include <filesystem>
namespace fs = std::filesystem;
#include "blit.h"

// Captures raw 8-bit indices through the actual client decoder, before render
// layer splitting. No commercial DEF data is read, exported or redistributed.
struct Capture final : IImageLoader
{
    std::vector<ui8> bytes;
    int x = 0, y = 0;
    Point size, corner, canvas;
    Point expected;
    Capture(int w = 450, int h = 400) : expected(w, h) {}
    void init(Point s, Point p, Point full, SDL_Color *palette) override
    {
        size = s;
        corner = p;
        canvas = full;
        check(canvas == expected, "DEF canvas");
        check(corner.x >= 0 && corner.y >= 0 && corner.x + size.x <= canvas.x &&
                  corner.y + size.y <= canvas.y,
              "frame bounds");
        bytes.resize(768 + canvas.x * canvas.y, 0);
        for (int i = 0; i < 256; ++i)
        {
            bytes[3 * i] = palette[i].r;
            bytes[3 * i + 1] = palette[i].g;
            bytes[3 * i + 2] = palette[i].b;
        }
    }
    ui8 *append(size_t n)
    {
        check(y < size.y && x + static_cast<int>(n) <= size.x, "DEF run exceeds row");
        auto p = bytes.data() + 768 + (corner.y + y) * canvas.x + corner.x + x;
        x += static_cast<int>(n);
        return p;
    }
    void load(size_t n, const ui8 *raw) override { std::copy_n(raw, n, append(n)); }
    void load(size_t n, ui8 fill) override { std::fill_n(append(n), n, fill); }
    void endLine() override
    {
        check(x == size.x, "short DEF line");
        x = 0;
        ++y;
    }
    void save(const fs::path &p)
    {
        check(y == size.y && !x, "row count");
        std::ofstream output(p, std::ios::binary);
        output.write(reinterpret_cast<const char *>(bytes.data()), bytes.size());
        check(output.good(), "write failure");
    }
};

static void exportMap(const fs::path &directory, const std::string &folder, const std::string &stem, int w,
                      int h, size_t count)
{
    const auto path = AnimationPath::builtin("SPRITES/" + folder + "/" + stem);
    CDefFile file(path);
    auto entries = file.getEntries();
    check(entries.size() == 1 && entries.begin()->first == 0 && entries.begin()->second == count,
          "map group and frame count " + stem);
    for (size_t i = 0; i < count; i++)
    {
        auto info = file.getFrameInfo(i, 0);
        check(info.format == 1 && info.fullWidth == w && info.fullHeight == h, "map frame header " + stem);
        Capture capture(w, h);
        file.loadFrame(i, 0, capture);
        capture.save(directory / (stem + ".0." + std::to_string(i) + ".bin"));
    }
    done(stem + " map art loaded through CDefFile, " + std::to_string(count) + " frames");
}

static void exportCels(const fs::path &directory)
{
    fs::create_directories(directory);
    for (auto name : {"ADEVOUR", "ACOPJAW"})
        exportMap(directory, "DEVOURER", name, 96, 64, 37);
    if(std::getenv("MARKS")){
        for(auto f:{"MawBase","MawGilt","MineGuard","Mechanical","Flying"}){
            std::string mark=std::string("devourer/")+f+".png";
            SurfacePtr icon(BitmapHandler::loadBitmap(ImagePath::builtin(mark)), &SDL_FreeSurface);
            check(icon && icon->w==51 && icon->h==51, mark);
            saveRGBA(icon.get(),directory/(std::string(f)+".rgba"));
        }
        done("Mine immunity, both Devour icons, Mechanical and Flying at 51 x 51");
    }
    if(std::getenv("GANTRY_ART")){
        exportMap(directory,"HOTA/FACTORY/MAPOBJECTS/DWELLINGS","AVGDREAD",96,96,25);
        exportMap(directory,"HOTA/FACTORY/MAPOBJECTS/DWELLINGS/FLAGPORT","FLAGFAC8",50,50,1);
        exportMap(directory,"DEVOURER/WORKS","GANTRY",153,150,30);
        exportMap(directory,"DEVOURER/WORKS","GANTRY-UP",182,169,30);
        for(auto k:{"Gantry","Gantry-Up"})for(auto name:{"-bonus","-hall"}){
            std::string part=std::string(k)+name;
            auto path=ImagePath::builtin("devourer/works/"+part+".png");
            SurfacePtr pic(BitmapHandler::loadBitmap(path), &SDL_FreeSurface);
            bool small=part.find("bonus")!=std::string::npos;
            check(pic && pic->w==(small?58:150)&&pic->h==(small?64:70),part);
            saveRGBA(pic.get(),directory/(part+".rgba"));
        }
        done("Building hall images and campaign icons decoded");

    }
    for (bool up : {false, true})
    {
        const auto *c = creature(up ? upKey : baseKey);
        const std::string stem = up ? "COPJAW" : "DEVOUR";
        auto path = c->animDefName.addPrefix("SPRITES/");
        check(path.getName() == "SPRITES/DEVOURER/" + stem, "unexpected DEF reference " + path.getName());
        if(std::getenv("CARDS"))checkIcons(c, up ? "copperjaw" : "devourer", directory);

        {
            for (const auto *image : {&c->mapAttackFromLeft, &c->mapAttackFromRight})
            {
                SurfacePtr pic(BitmapHandler::loadBitmap(*image), &SDL_FreeSurface);
                check(pic && pic->w == 96 && pic->h == 64 && pic->format->Amask, "map challenge image");
                saveRGBA(pic.get(),
                         directory / ("A" + stem + (image == &c->mapAttackFromLeft ? "L" : "R") + ".rgba"));
            }
            done(stem + " left and right adventure challenges decoded with alpha");
        }
        CDefFile file(path);
        auto entries = file.getEntries();
        check(entries.size()==20 && file.hasFrame(0,31)&&file.hasFrame(0,18), "pressure cycles");
        int total = 0;
        for (auto [group, count] : entries)
            for (size_t index = 0; index < count; ++index)
            {
                check(file.hasFrame(index, group), "missing DEF entry");
                auto info = file.getFrameInfo(index, group);
                check(info.format == 1 && info.fullWidth == 450 && info.fullHeight == 400, "frame header");
                Capture capture;
                file.loadFrame(index, group, capture);
                checkBlit(file, index, group, capture.bytes);
                capture.save(directory /
                             (stem + "." + std::to_string(group) + "." + std::to_string(index) + ".bin"));
                ++total;
            }
        check(total == 288, "frame count");
        done(stem + " all SDL surfaces, mirrored draws, selection and shadow control colours");
        std::cout << "PASS client CDefFile " << stem << " groups=" << entries.size() << " frames=" << total
                  << " canvas=450x400 format=1" << std::endl;
    }
}
