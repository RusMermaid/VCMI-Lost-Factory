// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
static void bearings(bool up){

    int reached=0;
    for(auto side:{AT,DF}){
        int x=side==AT?7:9;
        Hex nose(x,5),tail(x+(side==AT?-1:1),5);
        for(int i=0;i<187;i++){
            Hex p(i);
            if(p==nose||p==tail||!p.isAvailable()||std::min(Hex::getDistance(p,nose),Hex::getDistance(p,tail))!=1)continue;
            Scenario s(up,"core:monk",true,side);
            s.server.trace=false;
            s.battle.moveUnit(1,p);
            auto a=s.bite();
            check(s.validate(a)&&s.issue(a),"invalid contact on outside of double-wide base");
            check(s.other->isGhost()&&s.actor->getPosition()==nose&&s.server.strikes==0,"bearing did not swallow");
            check(s.server.effects.empty(),"detached target effect");
            check(s.server.bites==std::vector<int>{i},"wrong bite direction");
            std::cout<<"BEARING holder="<<nose.toInt()<<" victim="<<i<<" in-place body animation"<<std::endl;
            reached++;
        }
    }
    check(reached==16,"coverage of contact angles");
    done(std::string(up?"Copperjaw":"Devourer")+" reaches all 16 exterior contacts in the two orientations with the creature animation");
}
static void cycles(bool up){
    Scenario s(up);
    s.prepare();
    auto cell=s.other->getPosition();
    for(int i=0;i<7;i++){
        check(s.play(s.bite()),"cycle command");missing(s);
        check(s.battle.activeStack==0&&s.battle.getRound()==2+i*2,"cycle first turn");
        check(s.play(BattleAction::makeDefend(s.actor)),"cycle defend");
        s.report();
        check(!s.other->isGhost()&&s.other->getPosition()==cell&&s.other->getAvailableHealth()==1103,"cycle return");
        check(s.other->shots.available()==11&&s.actor->casts.available()==0,"charge or arrow drift");
        check(!s.actor->hasBonusOfType(BonusType::ENCHANTER)&&!s.actor->hasBonusOfType(BonusType::BIND_EFFECT),"ability residue");
        check(s.battle.getRound()==3+i*2&&s.battle.activeStack==0,"cycle second turn");
    }
    check(s.server.bites.size()==7&&s.server.effects.empty()&&s.server.strikes==0,"repeated single-jaw count");
    check(turns(s.other)==-1,"expired Bless retained");
    done(std::string(up?"Copperjaw":"Devourer")+" repeated seven complete same-ID captures with no strikes, no casts available and normal effect expiry");
}
static void explode(bool up,bool delayed){
    Scenario s(up,"core:monk",true,AT,37,"core:pikeman",1);
    s.prepare();
    auto place=s.other->getPosition();
    if(!delayed)check(s.play(s.bite()),"swallow command");
    else {
        check(s.play(s.bite()),"swallow before death");
        advanceOthers(s,0,2);
        advanceOthers(s,3,2);
    }
    missing(s);
    auto foe=s.battle.getStack(3);
    // Basic Magic Arrow is aimed at the captor. Use real StacksInjured and
    // process the death events as after a cast. No fake casualties added.
    check(spell(s,foe,15,{spells::Destination(s.actor)},true,1700),"Magic Arrow on captor");
    s.game.battles->flushPendingEvents(s.battle);
    s.report();
    check(!s.actor->alive()&&s.other->isValidTarget(false)&&s.other->getPosition()==place,"spell death failed");
    check(s.other->getAvailableHealth()==1103&&s.other->shots.available()==11&&!s.other->isGhost(),"spell death drift");
    done(std::string(up?"Copperjaw":"Devourer")+" StacksInjured spell death opens the jaws "+(delayed?"after the first activation":"in the capture round"));
}
static void wardChecks(bool up){
    Scenario s(up,"core:monk",true,AT,37,"core:pikeman",1);
    s.prepare();
    auto holder=s.actor;
    auto victim=s.other;
    auto guard=s.battle.getStack(3);
    s.battle.addUnitBonus(0,{flag(BonusType::MORALE,3)});
    check(holder->moraleVal()==0,"mechanism receives morale");
    check(!spell(s,guard,62,{spells::Destination(holder)}),"mechanism blind");
    check(!spell(s,guard,60,{spells::Destination(holder)},false,10000),"mechanism hypnotized");
    check(spell(s,holder,62,{spells::Destination(victim)}),"living blind control");
    s.bless(holder);
    check(s.play(s.bite()),"ward capture");missing(s);
    auto owner=s.battle.getStack(2);
    if(spell(s,owner,35,{spells::Destination(holder)})){
        check(spell(s,owner,35,{spells::Destination(holder)},true),"dispel failed");
    }else check(spell(s,guard,35,{spells::Destination(holder)},true),"could not dispel");
    check(turns(holder)<0,"Bless not removed");
    missing(s);
    advanceOthers(s,0,3);
    check(!victim->isGhost()&&!holder->hasBonusOfType(BonusType::BIND_EFFECT)&&holder->getMovementRange()>0,"dispel broke release");
    done(std::string(up?"Copperjaw":"Devourer")+" +3 morale suppressed, Blind/Hypnotize rejected, Dispel clears Bless without breaking the jaws");
}
static void departure(bool up){
    Scenario s(up,"core:monk",true,AT,37,"core:pikeman",1,5);
    s.prepare();
    auto ownstart=s.actor->getPosition(),place=s.other->getPosition();
    auto cmd=BattleAction::makeMeleeAttack(s.actor,place,Hex(place.getX()-1,place.getY()));
    check(s.validate(cmd)&&s.play(cmd),"approach-and-bite");
    missing(s);
    check(s.actor->getPosition()!=ownstart&&Hex::getDistance(s.actor->getPosition(),place)==1,"movement not applied");
    advanceOthers(s,0,3);
    check(s.other->getPosition()==place&&!s.other->isGhost()&&s.other->getAvailableHealth()==1103,"moving return");
    done(std::string(up?"Copperjaw":"Devourer")+" four steps then a single intact capture on the primary melee command");
}
static void edge(){
    for(bool up:{false,true}){
        measure("bearings",[&]{bearings(up);});
        measure("cycles",[&]{cycles(up);});
        measure("spell death",[&]{explode(up,false);});
        measure("late spell death",[&]{explode(up,true);});
        measure("wards",[&]{wardChecks(up);});
        measure("approach",[&]{departure(up);});
    }
}
