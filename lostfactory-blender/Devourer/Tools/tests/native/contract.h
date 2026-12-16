// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
static int turns(const CStack* st){
    auto v=st->getBonusesOfType(BonusType::ALWAYS_MAXIMUM_DAMAGE);
    return v->empty()?-1:(*v)[0]->turnsRemain;
}
static void missing(Scenario&s){
    auto *unit=s.other;
    check(unit->alive()&&unit->isGhost()&&!unit->getPosition().isValid(),"not inactive");
    check(!unit->isValidTarget(true)&&!unit->isValidTarget(false),"target filter");
    check(!s.battle.battleIsFinished().has_value(),"phantom victory");
    check(s.actor->getMovementRange()==s.actor->unitType()->getMovementRange()&&s.actor->canMove(),"carry changed ordinary movement");
    for(auto side:{AT,DF}){
        View v(s.battle,side);
        auto active=v.battleGetAllStacks(false);
        check(std::find(active.begin(),active.end(),unit)==active.end(),"in render list");
        for(int i=0;i<187;++i)check(v.battleGetUnitByPos(Hex(i),false)!=unit,"still occupies a hex");
        std::vector<battle::Units> queue;
        v.battleGetTurnOrder(queue,12,3);
        for(const auto&row:queue)for(auto *u:row)check(u!=unit,"captive scheduled");
    }
    check(s.battle.battleGetUnitByID(1)==unit,"missing stable ID");
}
static void clockProbe(bool wait,bool move,bool up=true,BattleSide side=AT,std::string enemy="core:monk"){
    Scenario s(up,enemy,false,side);
    // Ordinary undead cannot receive Bless. Start that real target wounded without the spell.
    if(enemy=="core:zombieLord") {int64_t damage=7; s.other->damage(damage);}
    else s.prepare();
    auto *u=s.other;
    auto before=u->getAvailableHealth();auto count=u->getCount();auto hp=u->getFirstHPleft();auto cell=u->getPosition();
    auto shots=u->shots.available();auto casts=u->casts.available();auto slot=u->unitSlot();auto faction=u->unitSide();
    check(s.play(s.bite()),"primary player command rejected");
    s.report();
    missing(s);
    std::cout<<"BUFF first "<<turns(u)<<std::endl;
    check(s.server.strikes==0,"successful swallow damaged");
    check(s.server.effects.empty(),"separate target animation");
    check(s.server.bites==std::vector<int>{cell.toInt()},"original creature must animate once facing the original hex");
    check(s.actor->casts.available()==0,"claw used a player charge");
    check(s.battle.getRound()==2&&s.battle.activeStack==0,"expected first normal activation");
    check(s.validate(BattleAction::makeMove(s.actor,Hex(6,3))),"ground move blocked while carrying");
    if(wait){
        check(s.play(BattleAction::makeWait(s.actor)),"wait failed");
        missing(s);s.report();
        check(s.battle.getRound()==2&&s.battle.activeStack==0,"wait changed turn clock");
    }
    if(move){
        s.battle.generateNewStack(4,CStackBasicDescriptor(creature("core:pikeman"),1),side,SlotID(6),cell);
        s.battle.getStack(4)->localInit(&s.battle);
    }
    check(s.play(BattleAction::makeDefend(s.actor)),"defend invalid");
    s.report();
    std::cout<<"BUFF second "<<turns(u)<<std::endl;
    check(s.battle.getRound()==3&&s.battle.activeStack==0,"second normal activation");
    check(!u->isGhost()&&u->getPosition().isAvailable(),"release failed");
    check((cell==u->getPosition())!=move,"return position");
    check(s.actor->getMovementRange()>0,"still immobilized");
    check(u->getAvailableHealth()==before&&u->getFirstHPleft()==hp&&u->getCount()==count,"HP or population drift");
    check(u->shots.available()==shots&&u->casts.available()==casts,"resource drift");
    check(u->unitSlot()==slot&&u->unitSide()==faction,"side or slot drift");
    if(enemy=="core:zombieLord"){ check(turns(u)==-1,"undead gained Bless");done("Zombie returned with original wounds, side and slot");return; }
    check(turns(u)==3,"timed Bless duration");
    done("same-ID clock incl. last enemy, original wound, resources, both visibility filters, full queue, slot, side and timed Bless");
}
