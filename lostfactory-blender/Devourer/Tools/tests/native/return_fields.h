// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
// Spot checks on the same ID in a board that changed between orders.
// The abilities and accessibility decisions are the ordinary game rules.
// For a scattered field isolate one engine-created patch, as in mines.h.
// The reserved-neighbour cases use inert blockers to remove tie randomness.
namespace returnsToField {
enum Kind { Solid, Hot, Hidden, Sand, Fallen };
constexpr const char *names[]={"Force Field","Fire Wall","Land Mine","Quicksand","corpse"};
enum Path { Direct, Detour, Rescue };
constexpr const char *routes[]={"origin","detour","death"};

static void cover(Scenario &s,Hex at,BattleSide side,int id) {
    check(at.isAvailable()&&!s.battle.battleGetUnitByPos(at,true),"occupied blocker cell");
    s.battle.generateNewStack(id,CStackBasicDescriptor(creature("core:pikeman"),1),side,SlotID(6),at);
    s.battle.getStack(id)->localInit(&s.battle);
    s.battle.addUnitBonus(id,{flag(BonusType::NOT_ACTIVE)});
}
static bool contains(Scenario &s,Hex at,bool solidOnly=false) {
    for(const auto &patch:s.battle.obstacles)
        if((!solidOnly||patch->blocksTiles())&&patch->getAffectedTiles().contains(at))return true;
    return false;
}
static void checkReturn(bool up,BattleSide side,Kind kind,Path route) {
    Scenario s(up,"core:monk",true,side,37,"core:pikeman",1);
    s.game.randomizer->setSeed(31248);
    auto *target=s.other;
    auto *caster=s.actor;
    auto *foe=s.battle.getStack(3);
    auto *ally=s.battle.getStack(2);
    s.prepare();
    const auto unitID=target->unitId();
    const auto cell=target->getPosition();
    const auto slot=target->unitSlot();
    const auto native=target->unitSide();
    const int delta=side==AT?1:-1;
    const auto at=route==Detour?Hex(8+delta,5):cell;
    check(s.play(s.bite()),"initial swallow");
    advanceOthers(s,0,2);
    missing(s);
    // Quicksand and mines scatter at cast time. The isolated patch lies
    // on the original cell or the sole nearest alternative in this case.
    std::shared_ptr<SpellCreatedObstacle> patch;
    if(kind==Solid||kind==Hot){
        check(spell(s,caster,kind==Solid?12:13,{spells::Destination(at)},true),"wall rejected");
        check(contains(s,at)&&contains(s,at,true)==(kind==Solid),"wall not laid");
    }else if(kind==Hidden||kind==Sand){
        check(spell(s,caster,kind==Sand?10:11,{spells::Destination()},true),"placement rejected");
        check(s.battle.obstacles.size()==4,"expected four scattered patches");
        patch=std::dynamic_pointer_cast<SpellCreatedObstacle>(s.battle.obstacles.front());
        check(patch&&patch->hidden&&!patch->revealed&&patch->passable,"missing hidden obstacle");
        check(patch->casterSide==side&&patch->trap==(kind==Sand),"wrong patch");
        s.battle.obstacles.resize(1);
        patch->pos=at;
        patch->customSize=BattleHexArray{at};
        check(contains(s,at)&&!contains(s,at,true),"bad isolated patch");
    }else{
        cover(s,at,side,4);
        auto *body=s.battle.getStack(4);
        check(body&&spell(s,foe,15,{spells::Destination(body)},true,1000),"no corpse");
        s.game.battles->flushPendingEvents(s.battle);
        check(!body->alive()&&!body->isGhost()&&body->getPosition()==at,"bad corpse");
    }
    if(route==Detour){
        int id=5;
        for(int i=0;i<187;++i){
            Hex p(i);
            if(p==at||!p.isAvailable()||s.battle.battleGetUnitByPos(p,true))continue;
            if(Hex::getDistance(cell,p)>1||contains(s,p,true))continue;
            cover(s,p,side,id++);
        }
        check(s.battle.battleGetUnitByPos(cell,true),"original cell not filled");
    }
    missing(s);
    check(ally->alive()&&foe->alive()&&target->getAvailableHealth()==1103,"damage inside");
    if(route==Rescue){
        check(spell(s,foe,15,{spells::Destination(caster)},true,1700),"lethal spell");
        s.game.battles->flushPendingEvents(s.battle);
        check(!caster->alive(),"holder survived lethal shot");
    }else{
        advanceOthers(s,0,3);
        check(caster->alive()&&!caster->hasBonusOfType(BonusType::BIND_EFFECT),"still loaded");
    }
    auto ret=target->getPosition();
    std::cout<<"LANDING "<<names[kind]<<" "<<routes[route]<<" "<<(up?"Copperjaw":"Devourer")
      <<" "<<(side==AT?"L":"R")<<" desired="<<at.toInt()<<" return="<<ret.toInt()
      <<" health="<<target->getAvailableHealth()<<" ammo="<<target->shots.available()
      <<" field="<<contains(s,at)<<" blocked="<<contains(s,ret,true)<<std::endl;
    check(s.battle.battleGetUnitByID(unitID)==target&&target->alive()&&!target->isGhost(),"identity");
    check(ret.isAvailable()&&target->isValidTarget(false)&&s.battle.battleGetUnitByPos(ret,true)==target,"missing return");
    check(slot==target->unitSlot()&&native==target->unitSide(),"slot or side");
    check(target->getCount()==37&&target->getAvailableHealth()==1103&&target->getFirstHPleft()==23,"health on release");
    check(target->shots.available()==11,"ammo on release");
    check(target->getAttack(false)==6&&target->getDefense(false)==4,"skill change");
    if(kind!=Fallen)check(contains(s,at),"obstacle prematurely removed");
    if(kind==Solid){
        check(contains(s,cell,true)&&!contains(s,ret,true)&&Hex::getDistance(cell,ret)==1,"obstruction ignored");
    }else check(ret==at,"passable field ignored");
    if(patch)check(!patch->revealed&&patch->hidden,"premature trigger");
    if(kind==Fallen){
        auto *body=s.battle.getStack(4,false);
        check(body&&!body->alive()&&body->getPosition()==at&&!body->isGhost(),"corpse changed");
    }
    if(route!=Rescue&&(kind==Hot||kind==Hidden||kind==Sand)){
        advanceOthers(s,1,3);
        const auto before=target->getAvailableHealth();
        check(before==1103&&target->getPosition()==at,"damage before ordinary turn");
        auto order=BattleAction::makeDefend(target);
        check(s.validate(order)&&s.issue(order),"released stack cannot defend");
        s.game.battles->flushPendingEvents(s.battle);
        auto damage=before-target->getAvailableHealth();
        std::cout<<"RESUMED "<<names[kind]<<" "<<routes[route]<<" "<<(up?"Copperjaw":"Devourer")
             <<" "<<(side==AT?"L":"R")<<" before="<<before<<" damage="<<damage<<" field="<<contains(s,at)
             <<" revealed="<<(patch?int(patch->revealed):-1)<<std::endl;
        if(kind==Hot)check(damage>0&&contains(s,at),"Fire Wall did not resume");
        if(kind==Hidden)check(damage>0&&!contains(s,at),"Land Mine did not resume");
        if(kind==Sand)check(damage==0&&contains(s,at)&&patch->revealed,"Quicksand did not resume");
    }
    done(std::string(up?"Copperjaw":"Devourer")+" "+(side==AT?"L ":"R ")+routes[route]+" / "+names[kind]);
}
static void run(){
    for(bool up:{false,true})for(auto side:{AT,DF})for(Kind k:{Solid,Hot,Hidden,Sand,Fallen})
     for(Path r:{Direct,Detour,Rescue}){
        if(r==Detour&&k==Solid)continue;
        measure(std::string("Landing ")+names[k]+" / "+routes[r],[&]{checkReturn(up,side,k,r);});
    }
}
}
