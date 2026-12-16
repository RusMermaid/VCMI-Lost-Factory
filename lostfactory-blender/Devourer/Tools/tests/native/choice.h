// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
#include "lib/CPlayerState.h"

// Exercise the exact library predicate used by both normal town orders and
// CGameHandler::buildStructure. The fixture supplies two equally rich owners.
// This code is only part of the independent test executable.
static void constructionChoices(bool exclusive)
{
    using Result=EBuildingState;
    const BuildingID a=BuildingID::DWELL_LVL_7,b=BuildingID::DWELL_LVL_8,
                     ap=BuildingID::DWELL_LVL_7_UP,bp=BuildingID::DWELL_LVL_8_UP;
    const std::array<BuildingID,4> slot{{a,ap,b,bp}};
    BattleWorld world;
    for(int p=0;p!=2;++p){
        auto &owner=world.players.try_emplace(PlayerColor(p),&world).first->second;
        owner.color=PlayerColor(p);
        for(auto kind:{EGameResID::WOOD,EGameResID::ORE,EGameResID::CRYSTAL,EGameResID::GOLD})
            owner.resources[kind]=100000;
    }
    const auto c=creature(baseKey)->getFactionID();
    auto start=[&](int owner,int form,bool setup) {
        auto t=std::make_unique<CGTownInstance>(&world);
        t->id=ObjectInstanceID(4+owner);
        t->ID=Obj::TOWN;
        t->subID=MapObjectSubID(c.getNum());
        t->tempOwner=PlayerColor(owner);
        t->built=0;
        if(setup){
            for(auto i:{BuildingID::FORT,BuildingID::TAVERN,BuildingID::TOWN_HALL,
                        BuildingID::DWELL_LVL_1,BuildingID::DWELL_LVL_2,BuildingID::DWELL_LVL_3,
                        BuildingID::DWELL_LVL_4,BuildingID::DWELL_LVL_5,BuildingID::DWELL_LVL_6,
                        BuildingID::BLACKSMITH,BuildingID::MARKETPLACE,BuildingID::MAGES_GUILD_1,BuildingID::MAGES_GUILD_2})
                t->addBuilding(i);
        }
        for(int i=0;i<4;++i)if(form&(1<<i))t->addBuilding(slot.at(i));
        return t;
    };
    int samples=0;
    auto measure=[&](const CGTownInstance &t,int i){
        ++samples;
        return world.canBuildStructure(&t,slot[i]);
    };
    auto expect=[&](const CGTownInstance &t,int i,bool yes,const std::string &key){
        auto result=measure(t,i);
        if((result==Result::ALLOWED)!=yes)
            throw std::logic_error("Town test "+key+" slot "+std::to_string(i)+" allowed="+std::to_string(yes)+" got state "+std::to_string(int(result)));
    };
    for(int p=0;p!=2;++p){
        // Include both grandfathered buildings on one map, and a town with
        // just an upgrade present. The latter is an invalid input for play,
        // but must still prevent building the other side on a normal order.
        for(int state=0;state!=16;++state){
            auto t=start(p,state,true);
            std::string result;
            for(int i=0;i<4;++i){
                auto r=measure(*t,i);
                result+=std::to_string(int(r));
                if(state&(1<<i)){
                    check(r==Result::ALREADY_PRESENT,"Map building is kept");
                    continue;
                }
                bool enemy=(state&(i<2?12:3))!=0;
                bool allowed=(!(i&1)||(state&(1<<(i-1)))) && !(exclusive&&enemy);
                check((r==Result::ALLOWED)==allowed,"Town "+std::to_string(p)+" state "+std::to_string(state)+" slot "+std::to_string(i)+" wanted "+std::to_string(allowed)+" got "+std::to_string(int(r)));
            }
            std::cout<<"CHOICE owner="<<p<<" starts="<<state<<" states="<<result<<std::endl;
        }
        for(int side:{0,2}){
            auto t=start(p,0,true);
            auto other=start(p,0,true);
            other->id=ObjectInstanceID(8+p);
            int rival=2-side;
            expect(*t,side,true,"free");
            expect(*t,rival,true,"rival free");
            t->addBuilding(slot[side]);
            t->built=1;
            expect(*t,rival,false,"same day");
            t->built=0;
            expect(*t,rival,!exclusive,"new day");
            expect(*t,side+1,true,"selected upgrade");
            expect(*other,rival,true,"other town of same player");
            other->addBuilding(slot[rival]);
            expect(*other,rival+1,true,"other upgrade");
            expect(*other,side,!exclusive,"reverse choice");
            t->addBuilding(slot[side+1]);
            expect(*t,rival,!exclusive,"after upgrade");
            t->tempOwner=PlayerColor(1-p);
            expect(*t,rival,!exclusive,"transfer");
            t=start(p,0,true);
            t->forbiddenBuildings.insert(slot[rival]);
            expect(*t,side,true,"respects map ban on alternative");
            expect(*t,rival,false,"respects map ban on rival");
            // A scenario can grant one tier-seven dwelling while omitting all
            // its usual requirements. This cannot create a bypass.
            for(int mask:{1,3}){
                auto gifted=start(p,mask<<side,false);
                if(rival==0){
                    for(auto id:{BuildingID::FORT,BuildingID::DWELL_LVL_1,BuildingID::DWELL_LVL_3,BuildingID::DWELL_LVL_5,BuildingID::MAGES_GUILD_1})gifted->addBuilding(id);
                }else{
                    for(auto id:{BuildingID::FORT,BuildingID::DWELL_LVL_1,BuildingID::DWELL_LVL_2,BuildingID::DWELL_LVL_4,BuildingID::DWELL_LVL_6,BuildingID::BLACKSMITH})gifted->addBuilding(id);
                }
                expect(*gifted,rival,!exclusive,"prebuilt without normal dependencies");
            }
            auto empty=start(p,0,false);
            expect(*empty,side,false,"no prerequisites");
        }
    }
    std::cout<<"CHOICE samples="<<samples<<" exclusive="<<exclusive<<" player_count=2"<<std::endl;
    done(exclusive?"Factory tier seven choice is local to its town":"Stock Factory permits both tier sevens");
}
