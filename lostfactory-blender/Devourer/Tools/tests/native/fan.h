// SPDX-License-Identifier: GPL-2.0-or-later
// The optional Cerberus arc belongs to disposable balance fixtures only.
#pragma once
static void fan(bool expectCapture) {
    for(bool up:{false,true}) for(auto side:{AT,DF}) for(bool mix:{false,true}){
        Scenario s(up,"core:monk",false,side,65,"",3);
        s.server.trace=false;
        check(s.actor->hasBonusOfType(BonusType::THREE_HEADED_ATTACK),"arc trial needs the QA-only bonus");
        check(!s.actor->hasBonusOfType(BonusType::BLOCKS_RETALIATION),"trial must pay normal retaliation");
        std::vector<Hex> wings;
        const auto nose=s.actor->getPosition();
        for(auto h:nose.getNeighbouringTiles())
            if(Hex::getDistance(h,s.other->getPosition())==1)wings.push_back(h);
        check(wings.size()==2,"expected two flanking hexes");
        for(int k=0;k<2;k++){
            auto wingSide=(mix&&k==0)?side:s.other->unitSide();
            s.battle.generateNewStack(2+k,CStackBasicDescriptor(creature("core:dwarf"),35),wingSide,SlotID(k),wings.at(k));
            s.battle.getStack(2+k)->localInit(&s.battle);
        }
        int old[4];
        for(int i=0;i<4;i++)old[i]=s.battle.getStack(i)->getAvailableHealth();
        check(s.validate(s.bite())&&s.issue(s.bite()),"wing trial command");
        int loss[4];
        for(int i=0;i<4;i++){
            loss[i]=old[i]-s.battle.battleGetUnitByID(i)->getAvailableHealth();
            check(s.battle.battleGetUnitByID(i)->isGhost()==(i==1&&expectCapture),"non-primary captive or missed intended capture");
        }
        std::cout<<"ARC "<<(up?"Copperjaw":"Devourer")<<" facing="<<(side==AT?"right":"left")
            <<" mixed="<<mix<<" enemies="<<(mix?2:3)<<" loss-main="<<loss[1]<<" wing-a="<<loss[2]<<" wing-b="<<loss[3]
            <<" retaliation="<<loss[0]<<" swallows="<<s.server.bites.size()<<std::endl;
        if(expectCapture){
            check(s.server.bites.size()==1 && s.server.strikes==0,"capture should replace the entire strike");
            check(loss[0]+loss[1]+loss[2]+loss[3]==0,"damage leaked into the capture");
            missing(s);
        }else{
            check(s.server.bites.empty()&&loss[1]>0&&loss[3]>0&&(mix?loss[2]==0:loss[2]>0),"ordinary three-hex attack");
            check(loss[0]>0,"retaliation unexpectedly disabled");
        }
        done(expectCapture?"primary alone swallowed, no collateral strike":"arc struck enemies only, primary returned a blow");
    }
}
