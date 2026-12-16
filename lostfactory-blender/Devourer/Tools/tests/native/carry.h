// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
// Exercise the normal human player's WALK command while a real stack is absent.
// A slower enemy remains to observe the interval before the second activation.
static void travelWithCargo(bool up, BattleSide side, const std::string &enemy, int variant)
{
    const int d=side==AT?1:-1;
    Scenario s(up,enemy,true,side);
    auto *u=s.other;
    auto *guard=s.battle.getStack(3);
    if(enemy=="core:zombieLord"){int64_t wound=7;u->damage(wound);}
    else s.prepare();
    const auto before=u->getAvailableHealth();
    const auto first=u->getFirstHPleft();
    const auto count=u->getCount();
    const auto shots=u->shots.available();
    const auto casts=u->casts.available();
    const auto cell=u->getPosition();
    const auto slot=u->unitSlot();
    const auto team=u->unitSide();
    const auto front=s.actor->getPosition();
    const auto attack=u->getAttack(false);
    check(s.validate(s.bite()) && s.play(s.bite()),"initial capture");
    missing(s);
    advanceOthers(s,0,2);
    const Hex dest(8-4*d,4),preferred(8-3*d,4);
    check(Hex::getDistance(front,dest)>1 && cell!=preferred,"different destination required");
    auto walk=BattleAction::makeMove(s.actor,dest);
    check(s.validate(walk)&&s.play(walk),"ordinary walk while carrying");
    check(s.actor->getPosition()==dest && s.battle.getRound()==2 && s.battle.activeStack==3,"walk skipped the intervening turn");
    missing(s);
    check(!s.battle.battleGetUnitByPos(cell,true)&&!s.battle.battleGetUnitByPos(preferred,true),"occupied while captive");
    if(variant==1){
        // Put an independent, unmodified stack on the translated cell.
        s.battle.generateNewStack(4,CStackBasicDescriptor(creature("core:pikeman"),1),side,SlotID(6),preferred);
        s.battle.getStack(4)->localInit(&s.battle);
    }
    if(variant==2){
        check(spell(s,guard,15,{spells::Destination(s.actor)},true,5000),"killing blow");
        // As with VCMI's cast command, finish the event queue after a direct cast.
        s.game.battles->flushPendingEvents(s.battle);
        check(!s.actor->alive() && s.battle.getRound()==2,"death must end countdown immediately");
    } else {
        advanceOthers(s,0,3);
        check(s.actor->getPosition()==dest,"carrier displaced");
    }
    s.report();
    check(s.battle.battleGetUnitByID(1)==u && !u->isGhost() && u->isValidTarget(false),"real stack unavailable after walk");
    auto result=u->getPosition();
    if(variant==1){
        check(s.battle.battleGetUnitByPos(preferred,true)==s.battle.getStack(4),"occupant overwritten");
        check(Hex::getDistance(result,preferred)==1,"missed nearest legal hex after walking");
    } else check(result==preferred && result!=cell,"wrong offset after walk");
    check(u->getAvailableHealth()==before && u->getCount()==count && u->getFirstHPleft()==first,"health or population drift");
    check(u->shots.available()==shots && u->casts.available()==casts,"resource drift");
    check(u->unitSlot()==slot && u->unitSide()==team,"slot or team drift");
    check(u->getAttack(false)==(attack+1)/2,"release reduction missing");
    if(variant!=2 && enemy=="core:monk")check(turns(u)==3,"duration drift");
    std::cout<<"CARRY actor="<<s.actor->unitType()->getJsonKey()<<" side="<<int(side)<<" captive="<<enemy
             <<" mode="<<variant<<" from="<<front.toInt()<<" to="<<dest.toInt()<<" origin="<<cell.toInt()
             <<" preferred="<<preferred.toInt()<<" released="<<result.toInt()<<" id="<<u->unitId()<<" hp="<<before
             <<" ammo="<<shots<<" round="<<s.battle.getRound()<<std::endl;
}
static void carryTest(){
    for(bool up:{false,true})for(auto side:{AT,DF})for(auto name:{"core:monk","core:fireElemental","core:zombieLord"})
        for(int mode:{0,1,2})measure(std::string(up?"Copperjaw ":"Devourer ")+name+" walk "+std::to_string(mode),[&]{
            travelWithCargo(up,side,name,mode);
            done("player walk, same captive, translated offset or nearest cell, clock or death");
        });
}
