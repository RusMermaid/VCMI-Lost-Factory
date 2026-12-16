// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
// Stress the command handler, event queue and same-ID return with the
// force-100 QA data only. No replacement implementations of combat mechanics.
static void captureAfterWait(bool up, BattleSide from) {
    Scenario s(up,"core:monk",true,from);
    s.prepare();
    auto old=s.other->getPosition();
    check(s.play(BattleAction::makeWait(s.actor)),"cannot wait before capture");
    advanceOthers(s,0,1);
    check(s.other->alive()&&s.actor->alive(),"lost before wait");
    check(s.play(s.bite()),"late capture");
    missing(s);
    check(s.battle.getRound()==2,"first round did not end");
    advanceOthers(s,0,2);
    missing(s);
    check(s.play(BattleAction::makeWait(s.actor)),"wait while full");
    advanceOthers(s,0,2);missing(s);
    check(s.play(BattleAction::makeDefend(s.actor)),"defend after wait");
    advanceOthers(s,0,3);
    check(!s.other->isGhost()&&s.other->getPosition()==old,"release after wait");
    check(s.other->getAvailableHealth()==1103&&s.other->shots.available()==11,"HP or ammo on late capture");
    check(turns(s.other)==3,"effect duration after two waits");
    check(s.server.strikes==0&&s.server.bites.size()==1,"unexpected damage on late capture");
    s.report();
    done("Wait then capture. Waiting again while carrying adds no release tick.");
}
static void armouredTarget(bool up,BattleSide from) {
    Scenario s(up,"core:ogreMage",true,from);
    int casts=s.other->casts.available();
    check(casts>1,"not an available caster");
    s.prepare(19);
    auto old=s.other->getAvailableHealth();
    s.battle.addUnitBonus(1,{flag(BonusType::MAGIC_RESISTANCE,100),flag(BonusType::MAGIC_MIRROR,100)});
    s.battle.addUnitBonus(0,{flag(BonusType::ADDITIONAL_ATTACK,2),flag(BonusType::LUCK,3)});
    check(s.play(s.bite()),"magic wards");
    missing(s);
    advanceOthers(s,0,3);
    check(s.other->alive()&&!s.other->isGhost(),"lost under ward");
    check(s.other->casts.available()==casts-1&&s.other->getAvailableHealth()==old,"wound or cast changed");
    check(s.other->hasBonusOfType(BonusType::MAGIC_MIRROR),"innate ward lost");
    check(s.actor->getAvailableHealth()==s.actor->getCount()*s.actor->getMaxHealth(),"reflected into holder");
    check(s.server.strikes==0&&s.server.bites.size()==1,"extra bite despite substitution");
    s.report();
    done("Living caster with 100% magic resistance and mirror, spent cast, extra strikes and Luck");
}
static void packedDeath(bool up, BattleSide from) {
    Scenario s(up,"core:monk",true,from,37,"core:pixie",1);
    s.prepare();
    auto before=s.other->getAvailableHealth();
    check(s.play(s.bite()),"swallow before crowding");
    missing(s);
    const auto f=s.actor->getPosition(),b=s.actor->occupiedHex();
    // Seal every legal cell except those currently under the dying holder.
    int id=4;
    for(int i=0;i<187;i++){
        Hex h(i);
        if(!h.isAvailable()||s.battle.battleGetUnitByPos(h,true))continue;
        s.battle.generateNewStack(id,CStackBasicDescriptor(creature("core:pikeman"),1),from,SlotID(6),h);
        s.battle.getStack(id)->localInit(&s.battle);
        s.battle.addUnitBonus(id,{flag(BonusType::NOT_ACTIVE)});
        id++;
    }
    s.server.trace=false;
    auto *foe=s.battle.getStack(3);
    check(spell(s,foe,15,{spells::Destination(s.actor)},true,1700),"lethal spell");
    s.game.battles->flushPendingEvents(s.battle);
    auto dst=s.other->getPosition();
    check(!s.actor->alive()&&!s.other->isGhost(),"trapped when holder died");
    check(dst==f||dst==b,"returned over a third unit");
    check(s.other->getAvailableHealth()==before&&s.other->shots.available()==11,"count or resources changed");
    check(s.other->getAttack(false)==6&&s.other->getDefense(false)==4,"permanent reduction on death");
    for(int i=4;i<id;++i)check(s.battle.getStack(i)->alive(),"other occupant damaged");
    std::cout<<"SATURATED death released stack on "<<dst.toInt()<<" front "<<f.toInt()<<" back "<<b.toInt()<<std::endl;
    s.report();done("On a saturated field the dying holder frees space for its captive");
}
static void extraTests(){
    for(bool up:{false,true})for(auto side:{AT,DF}){
        measure("late wait",[&]{captureAfterWait(up,side);});
        measure("mirror and casts",[&]{armouredTarget(up,side);});
        measure("packed death",[&]{packedDeath(up,side);});
    }
}
