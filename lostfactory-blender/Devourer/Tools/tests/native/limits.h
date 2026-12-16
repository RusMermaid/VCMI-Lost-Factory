// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
static Bonus flag(BonusType type, int n=1,int span=0){
    Bonus b;
    b.type=type;b.val=n;b.source=BonusSource::OTHER;b.duration=span?BonusDuration::N_TURNS:BonusDuration::ONE_BATTLE;
    b.turnsRemain=span;return b;
}
static void repairs(bool up,bool eng,bool held){
    auto tech=std::string("hota.factory:")+(eng?"hotaEngineer":"hotaMechanic");
    Scenario s(up,"core:monk",true,AT,37,tech);
    auto *u=s.actor,*r=s.battle.getStack(2);
    auto *spellobj=LIBRARY->spells()->getByName("hota.factory:hotaRepair");
    check(spellobj&&u->hasBonusOfType(BonusType::MECHANICAL),"missing Mechanical");
    check(u->valOfBonuses(BonusType::KING)==3,"lost stock Slayer classification");
    check(!u->isLiving()&&u->moraleVal()==0&&!u->hasBonusOfType(BonusType::FLYING),"morale or ground status");
    check(u->casts.available()==0&&!u->hasBonusOfType(BonusType::SPELLCASTER)&&!u->hasBonusOfType(BonusType::NO_SPELLCAST_BY_DEFAULT)&&u->shots.available()==0,"old caster or shooter");
    if(held){s.prepare();check(s.issue(s.bite()),"held");missing(s);}
    s.battle.nextTurn(2,BattleUnitTurnReason::TURN_QUEUE);
    auto cmd=BattleAction::makeAdjacentSpell(r,r->getPosition(),u,spellobj->getId());
    check(!s.validate(cmd),"repair allowed at full HP");
    auto before=u->getAvailableHealth();
    int64_t injury=u->getMaxHealth()+1;u->damage(injury);
    check(!spell(s,r,38,{spells::Destination(u)}),"ordinary Resurrection");
    check(!spell(s,r,40,{spells::Destination(r),spells::Destination(u)}),"sacrificial removal");
    check(s.validate(cmd)&&s.issue(cmd),"Factory Repair denied");
    int64_t repaired=u->getAvailableHealth()-before+injury;
    check(repaired==(eng?20:10),"wrong repair volume");
    check(u->getCount()==5&&r->casts.available()==0,"wrong casualty repair");
    if(held)missing(s);
    done(std::string(up?"Copperjaw":"Devourer")+" | "+tech+" | "+std::to_string(repaired)+" HP and casualty restored | "+(held?"holding":"empty"));
}
static void skip(){
    Scenario s(true,"core:monk",true);
    s.prepare();
    check(s.play(s.bite()),"held");missing(s);
    s.battle.addUnitBonus(0,{flag(BonusType::NOT_ACTIVE,1,2)});
    check(s.battle.activeStack==3,"other not active");
    check(s.play(BattleAction::makeDefend(s.battle.getStack(3))),"end R1");
    check(s.battle.getRound()==2&&s.battle.activeStack==3,"external turn suppression");
    check(s.play(BattleAction::makeDefend(s.battle.getStack(3))),"end R2");
    s.report();
    check(s.battle.getRound()==3&&s.battle.activeStack==0&&s.other->isGhost(),"time elapsed during lost turn");
    advanceOthers(s,0,4);s.report();
    check(!s.other->isGhost()&&turns(s.other)==2,"missed second normal turn");
    done("external turn suppression skips a full round without consuming a turn");
}
static void morale(){
    Scenario s(true,"core:monk",true);
    s.prepare();
    check(s.issue(s.bite()),"swallow");missing(s);
    // Mechanical creatures cannot draw good morale. Inject an engine turn-reason
    // pack at its proper point, before the round changes, to exercise the guard.
    s.battle.nextTurn(0,BattleUnitTurnReason::MORALE);
    check(s.play(BattleAction::makeDefend(s.actor)),"morale defend");
    check(s.battle.getRound()==1,"bad setup");
    advanceOthers(s,0,2);missing(s);
    advanceOthers(s,0,3);s.report();
    check(!s.other->isGhost(),"morale clock");
    done("synthetic MORALE activation in the capture round does not advance the clock");
}
static void multistrike(){
    Scenario s(true,"core:monk",true,AT,6001,"",1);
    s.battle.addUnitBonus(0,{flag(BonusType::ADDITIONAL_ATTACK,2)});
    s.prepare();auto hp=s.other->getAvailableHealth();
    check(s.issue(s.bite()),"multi-strike");s.report();
    check(s.server.strikes==0&&s.other->getAvailableHealth()==hp&&s.other->isGhost(),"extra hit damages");
    done("triple attack suppressed on success, 6001 wounded Monks held by one");
}
static void retaliation(){
    Scenario s;
    s.battle.nextTurn(1,BattleUnitTurnReason::TURN_QUEUE);
    auto cmd=BattleAction::makeMeleeAttack(s.other,s.actor->getPosition(),s.other->getPosition());
    check(s.validate(cmd)&&s.issue(cmd),"enemy melee failed");s.report();
    check(!s.other->isGhost()&&s.server.strikes==2&&s.other->getAvailableHealth()<1110,"retaliation captured");
    done("empty holder never swallows on retaliation");
}
static void blockedAll(){
    Scenario s;
    s.prepare();
    check(s.play(s.bite()),"swallow");missing(s);
    s.server.trace=false;
    int k=2,holeId=-1;
    Hex hole(14,0);
    for(int i=0;i<187;i++){
        Hex h(i);
        if(!h.isAvailable()||s.battle.battleGetUnitByPos(h,true)) continue;
        // Deliberately impossible army size. Represents a test-only inert wall of occupants.
        s.battle.generateNewStack(k,CStackBasicDescriptor(creature("core:pikeman"),1),AT,SlotID(6),h);
        s.battle.getStack(k)->localInit(&s.battle);
        s.battle.addUnitBonus(k,{flag(BonusType::NOT_ACTIVE)});
        if(h==hole)holeId=k;
        k++;
    }
    check(holeId>=2,"hole");
    std::cout<<"SATURATED inserted="<<k-2<<std::endl;
    check(s.play(BattleAction::makeDefend(s.actor)),"finish first activation");s.report();
    check(s.battle.getRound()==3&&s.battle.activeStack==0,"all occupied loop");
    check(s.other->isGhost()&&s.actor->getMovementRange()>0,"lost hold on saturated board");
    for(int i=2;i<k;i++)check(s.battle.getStack(i)->alive()&&s.battle.getStack(i)->getCount()==1,"occupant damaged");
    s.battle.removeUnit(holeId);
    check(s.play(BattleAction::makeDefend(s.actor)),"try release after freeing test cell");s.report();
    check(!s.other->isGhost()&&s.other->getPosition()==hole&&s.other->getAvailableHealth()==1103,"single free cell retry");
    done("all cells occupied, no overwrite, next activation retries after a cell opens");
}
static void targetOnReturn(){
    Scenario s(true,"core:archangel",true);
    // Negative control, native two-hex defender cannot enter hold.
    check(s.issue(s.bite()),"attack");check(!s.other->isGhost()&&s.server.strikes>0,"archangel capture");
    done("two-hex tier-seven target rejected");
}
static void limits(){
    for(bool upgrade:{false,true})for(bool engineer:{false,true})for(bool loaded:{false,true})
        measure("repair",[&]{repairs(upgrade,engineer,loaded);});
    measure("skip",skip);
    measure("morale",morale);
    measure("extra hits",multistrike);
    measure("retaliation",retaliation);
    measure("large",targetOnReturn);
    measure("blockedAll",blockedAll);
}
