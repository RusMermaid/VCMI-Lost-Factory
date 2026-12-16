// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
#include "lib/IGameSettings.h"
// Controlled engine RNG probe only. Each row is the first n ability rolls
// of a fresh army stream with no intervening ability. This is an upper
// opportunity scenario, not a combat prediction. No range, death, target,
// adjacency or tactical decision is simulated here.
static void splitOdds(){
    Scenario s;
    constexpr int seeds=20000;
    auto bias=s.game.gs->getSettings().getInteger(EGameSettings::COMBAT_ABILITY_BIAS);
    std::cout<<"BIAS "<<bias<<" fresh streams "<<seeds<<std::endl;
    for(int p:{5,10,12,15,20,30}){
        std::array<int,7> one{},two{},total{};
        for(int i=0;i<seeds;++i){
            GameRandomizer g(*s.game.gs);
            g.setSeed(150013+487*i);
            int hits=0;
            for(int j=0;j<7;++j){
                if(g.rollCombatAbility(ObjectInstanceID(0),p))++hits;
                one[j]+=(hits>0);two[j]+=(hits>=2);total[j]+=hits;
            }
        }
        for(int j=0;j<7;++j){
            check(one[j]>=two[j]&&total[j]>=one[j]+two[j],"RNG prefix");
            check(!j||one[j]>=one[j-1],"cumulative prefix");
            std::cout<<"ODDS rate="<<p<<" attempts="<<j+1<<" seeds="<<seeds<<" atLeastOne="<<one[j]<<" atLeastTwo="<<two[j]<<" totalHits="<<total[j]<<std::endl;
        }
        check(std::abs(one[0]-seeds*p/100)<300,"first trial distribution");
    }
    done("independent fresh streams, seven consecutive same-army rolls per seed per setting");
}
