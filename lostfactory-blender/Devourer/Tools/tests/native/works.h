// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
#include "lib/entities/faction/CTown.h"
#include "lib/entities/building/CBuilding.h"
#include "lib/entities/faction/CFaction.h"
#include "lib/mapObjectConstructors/CObjectClassesHandler.h"
#include "lib/mapObjectConstructors/DwellingInstanceConstructor.h"
#include "lib/mapObjects/ObjectTemplate.h"
static void dwellingRegistry(bool requireArt)
{
    auto town=creature(baseKey)->getFactionID().toFaction()->getTown();
    check(town && town->creatures.size()==8,"Eight Factory recruit rows");
    const auto id=[](const std::string &name){return creature(name)->getId();};
    for (int i=0;i<8;i++) {
        const auto &row=town->creatures.at(i);
        std::cout<<"FACTORY_ROW "<<i+1;
        for (const auto &key:row) std::cout<<" "<<key.toCreature()->getJsonKey();
        std::cout<<std::endl;
    }
    auto fourth=town->creatures.at(3);
    check(fourth.size()==2 && fourth.at(0)==id(requireArt?"lostfactory:glider":"hota.factory:automaton") &&
          fourth.at(1)==id(requireArt?"lostfactory:sapperGlider":"hota.factory:sentinelAutomaton"),"Manufactory tier IV has both correct recruits");
    {
        auto &reg=LIBRARY->objtypeh->getHandlerFor(*LIBRARY->identifiers(),"hota.factory","core:creatureGeneratorCommon","factoryLevel4");
        auto &dw=dynamic_cast<const DwellingInstanceConstructor &>(reg);
        auto recruits=dw.getProducedCreatures();
        check(recruits.size()==1 && recruits.at(0)==fourth.at(0).toCreature(),"External Manufactory matches the town");
        std::cout<<"MANUFACTORY "<<dw.getJsonKey()<<" "<<recruits.at(0)->getJsonKey()<<std::endl;
    }
    done("Tier IV town and adventure recruit keys");
    for (int i=6;i<=7;i++) {
        const auto &row=town->creatures.at(i);
        check(row.size()==2,"No third tier 7 option or bonus upgrade");
        check(row[0]==id(i==6?"hota.factory:hotaCouatl":baseKey) &&
              row[1]==id(i==6?"hota.factory:crimsonCouatl":upKey),"Unchanged row identifiers");
        std::cout<<"TIER "<<i+1<<" "<<row[0].getNum()<<" "<<row[1].getNum()<<"\n";
    }
    done("Factory 7A and 7B slots");
    for(const auto &s:town->clientInfo.structures) {
        auto b=s->getBuilding();
        if(!b)continue;
        int k=b->bid.getNum();
        if(k!=36&&k!=43&&k!=150&&k!=151)continue;
        std::cout<<"PLACE "<<k<<" "<<s->identifier<<" "<<s->pos.x<<","<<s->pos.y<<","<<s->pos.z<<" hidden="<<s->hiddenUpgrade
                 <<" "<<s->areaName.getName()<<" "<<s->defName.getName()<<" "<<s->borderName.getName()<<" "<<s->campaignBonus.getName()<<std::endl;
        std::cout<<"DESCR "<<b->getDescriptionTextID()<<" "<<b->getDescriptionTranslated()<<std::endl;
        if(k<150)continue;
        bool up=k==151;
        check(s->pos==int3(427,up?162:181,2)&&!s->hiddenUpgrade,"Town anchor and depth");
        check(b->resources[EGameResID::GOLD]==(up?15000:10000) && b->resources[EGameResID::ORE]==(up?10:20)
           && b->resources[EGameResID::CRYSTAL]==20,"Original material cost");
        auto prerequisite=up?BuildingID::MARKETPLACE:BuildingID::DWELL_LVL_6;
        check(b->requirements.test([&](const BuildingID &r){return r==prerequisite;}) &&
           !b->requirements.test([&](const BuildingID &r){return r!=prerequisite;}),"Stock requirement");
        if(up)check(b->upgrade==BuildingID::DWELL_LVL_8,"Same upgrade path");
        if(requireArt) {
            check(b->getDescriptionTranslated().find(up?"Copperjaw":"Devourer")!=std::string::npos,"7B English translation");
            check(boost::algorithm::icontains(s->defName.getName(),"devourer/works/"),"Private art resolved");
        }
        done(up?"Upgraded Gantry cost, prerequisites and placement":"Gantry cost, prerequisites and placement");
    }
    for (auto sub:{"factoryLevel7","factoryLevel7-2"}) {
        auto &registry=LIBRARY->objtypeh->getHandlerFor(*LIBRARY->identifiers(),"hota.factory","core:creatureGeneratorCommon",sub);
        auto &dw=dynamic_cast<const DwellingInstanceConstructor &>(registry);
        auto stock=std::string(sub)=="factoryLevel7";
        auto produced=dw.getProducedCreatures();
        check(produced.size()==1&&produced.at(0)==creature(stock?"hota.factory:hotaCouatl":baseKey),"Original external recruit type");
        std::cout<<"OUTDOOR "<<sub<<" "<<dw.getIndex()<<"/"<<dw.getSubIndex()<<" "<<dw.getJsonKey()<<" templates="<<dw.getTemplates().size()
                 <<" banned="<<dw.isBannedForRandomDwelling()<<" icon="<<dw.getKingdomOverviewImage().getName()<<std::endl;
        check(dw.getTemplates().size()==1 && !dw.isBannedForRandomDwelling(),"Unchanged one-template random dwelling");
        auto t=dw.getTemplates().at(0);
        auto point=t->getVisitableOffset();
        std::cout<<"SURFACE "<<t->stringID<<" "<<t->animationFile.getName()<<" editor="<<t->editorAnimationFile.getName()
                 <<" priority="<<t->printPriority<<" entry="<<point.x<<","<<point.y<<","<<point.z<<" terrains="<<t->getTotalAllowedTerrains()<<std::endl;
        check(t->getWidth()==3&&t->getHeight()==3,"3x3 object");
        int access=0,visible=0,blocked=0;
        std::cout<<"MASK ";
        for(int y=2;y>=0;--y) {
            for(int x=2;x>=0;--x){
                visible+=t->isVisibleAt(x,y);access+=t->isVisitableAt(x,y);blocked+=t->isBlockedAt(x,y);
                std::cout<<(t->isVisitableAt(x,y)?'A':t->isBlockedAt(x,y)?'B':t->isVisibleAt(x,y)?'V':'0');
            }
            std::cout<<"/";
        }
        std::cout<<" visible="<<visible<<" blocked="<<blocked<<" accessible="<<access<<std::endl;
        check(visible==9 && access==1 && blocked==2 && point==int3(0,0,0),"Tile flags and entry");
        done(stock?"Original Serpentarium remains":"Original map Gantry still resolves");
    }
}
