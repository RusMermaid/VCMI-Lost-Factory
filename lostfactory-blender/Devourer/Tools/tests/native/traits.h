// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
#include "lib/json/JsonNode.h"
#include "lib/IBonusTypeHandler.h"

// Read the data that the unmodified client presents, including creature
// abilities inherited by the player's current Factory configuration.
static void factoryTraits(bool revised)
{
    const auto town=creature(baseKey)->getFactionID().toFaction()->getTown();
    check(town && town->creatures.size()==8,"Factory table loaded");
    std::vector<const CCreature *> subjects;
    for(const auto & row : town->creatures)
        for(const auto & id : row)
            if(id.toCreature()->getJsonKey()=="lostfactory:glider" || id.toCreature()->getJsonKey()=="lostfactory:sapperGlider") {
                auto g=id.toCreature();
                check(revised && g->getLevel()==4 && g->hasBonusOfType(BonusType::FLYING) && g->hasBonusOfType(BonusType::MECHANICAL),"Check both Gliders' creature traits");
                std::cout<<"FLYER "<<g->getJsonKey()<<" "<<g->getBaseSpeed()<<" "<<g->getBaseHitPoints()<<std::endl;
                // The original Automata still exist. Compare their effective bonuses with the control roster.
                subjects.push_back(creature(g->getJsonKey()=="lostfactory:glider"?"hota.factory:automaton":"hota.factory:sentinelAutomaton"));
            } else subjects.push_back(id.toCreature());
    subjects.push_back(creature("hota.factory:sandwormLarva"));
    subjects.push_back(creature("core:redDragon"));
    subjects.push_back(creature("core:hydra"));
    int serpents=0;
    for(const auto * c : subjects)
    {
        const auto key=c->getJsonKey();
        const bool serpent=key=="hota.factory:hotaCouatl" || key=="hota.factory:crimsonCouatl";
        if(serpent)++serpents;
        int special=0;
        const auto & table=c->getExportedBonusList();
        for(const auto & b : table)
        {
            if (b->source!=BonusSource::CREATURE_ABILITY)
                continue;
            auto item=b->toJsonNode();
            // In 4255aa3 this enum's JSON name serializes as an empty string.
            // Read the enum on the actual Bonus for an unambiguous comparison.
            if(b->type==BonusType::BATTLE_EVENT_TRIGGER)
                item["type"].String()="BATTLE_EVENT_TRIGGER";
            item["creature"].String()=key;
            item["customIcon"].String()=b->customIconPath.getOriginalName();
            // Same precedence as CStackInstance::bonusToGraphics, for comparing the
            // raw key and the actual texture selected by the unmodified engine.
            const auto resolved=b->customIconPath.empty()?LIBRARY->getBth()->bonusToGraphics(b):b->customIconPath;
            item["resolved"].String()=resolved.getOriginalName();
            item["hidden"].Bool()=b->hidden;
            std::cout<<"TRAIT "<<item.toCompactString()<<std::endl;
            if(b->type==BonusType::SKELETON_TRANSFORMER_TARGET)
            {
                ++special;
                if(serpent||key=="core:redDragon"||key=="core:hydra")
                    check(b->subtype.as<CreatureID>()==creature("core:boneDragon")->getId(),"Bone Dragon conversion target");
            }
        }
        if(serpent)
        {
            check(special==(revised?0:1),"Both Couatls use the requested Skeleton Transformer rule");
            check(c->hasBonusOfType(BonusType::FLYING) && c->hasBonusOfType(BonusType::KING),"Flight and Slayer eligibility survive");
            check(c->hasBonusOfType(BonusType::SPELLCASTER),"Meditation survives");
        }
        if(key=="core:redDragon"||key=="core:hydra")
            check(special==1,"Other dragon and hydra conversions stay active");
        std::cout<<"REGULAR "<<key<<" id="<<c->getIndex()
          <<" A="<<c->getBaseAttack()<<" D="<<c->getBaseDefense()<<" HP="<<c->getBaseHitPoints()<<" DMG="<<c->getBaseDamageMin()<<"-"<<c->getBaseDamageMax()
          <<" SPD="<<c->getBaseSpeed()<<" AI="<<c->getAIValue()<<" VALUE="<<c->getFightValue()<<" GROWTH="<<c->getGrowth()<<std::endl;
    }
    check(serpents==2,"Both Couatls measured");
    done("Factory abilities, independent Skeleton Transformer controls");
}
