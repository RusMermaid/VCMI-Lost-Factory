// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
// Run against the pinned stock engine with the separate forced-success data.
// Give the actual bonus types used by the specified combat conditions.
static void hostileField(bool up, int condition) {
    Scenario s(up,"core:monk",true);
    s.prepare();
    const std::string cases[]={"Cape of Silence", "Orb and Cursed Ground", "Enchanter cooldown", "Regeneration"};
    if (condition==0) {
        s.battle.addNewBonus(std::make_shared<Bonus>(flag(BonusType::BLOCK_MAGIC_BELOW,3)));
        check(s.battle.battleMinSpellLevel(AT)==3, "invalid Cape setup");
    }
    if (condition==1) {
        s.battle.addUnitBonus(0,{flag(BonusType::BLOCK_ALL_MAGIC),flag(BonusType::BLOCK_CREATURE_MAGIC)});
        check(s.actor->hasBonusOfType(BonusType::BLOCK_ALL_MAGIC)&&s.actor->hasBonusOfType(BonusType::BLOCK_CREATURE_MAGIC),"missing suppression");
    }
    if (condition==2) {
        s.battle.getSide(AT).enchanterCounter=9;
        s.battle.getSide(DF).enchanterCounter=6;
    }
    if (condition==3) s.battle.addUnitBonus(1,{flag(BonusType::HP_REGENERATION,100)});
    check(s.play(s.bite()),"missing primary order");missing(s);
    advanceOthers(s,0,2);
    missing(s);
    advanceOthers(s,0,3);
    s.report();
    check(s.other->isValidTarget(false)&&!s.other->isGhost(),cases[condition]+" blocked scheduled release");
    check(s.other->getAvailableHealth()==1103 && s.other->shots.available()==11,"damage or healing while hidden");
    check(!s.actor->hasBonusOfType(BonusType::ENCHANTER)&&s.actor->casts.available()==0,"leftover ability");
    if(condition==2)check(s.battle.getEnchanterCounter(AT)==7&&s.battle.getEnchanterCounter(DF)==4,"enchanter counters disturbed");
    if(condition==3){
        advanceOthers(s,1,3);
        check(s.other->getAvailableHealth()==1110,"Regeneration did not resume on normal turn");
    }
    done(std::string(up?"Copperjaw":"Devourer")+" releases on schedule with "+cases[condition]);
}
static void hazards() {
    for(bool up:{false,true})for(int k=0;k<4;++k)
        measure("field "+std::to_string(k),[&]{hostileField(up,k);});
}
