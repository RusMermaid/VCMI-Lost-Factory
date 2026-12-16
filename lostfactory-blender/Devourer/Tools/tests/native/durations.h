// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
// Use the game's actual timed spells. Check the front creature separately
// from aggregate hit points, which change when a maximum-HP effect expires.
namespace timedConditions {
static int poisonLoss(const CStack *unit) {
    auto loss=unit->getFirstBonus(Selector::source(BonusSource::SPELL_EFFECT,BonusSourceID(SpellID(71))).And(Selector::type()(BonusType::STACK_HEALTH)));
    return loss?loss->val:0;
}
static void resumed(Scenario&s,int round,const std::string&stage) {
    check(poisonLoss(s.other)==-10&&s.other->getMaxHealth()==27,"bad poison start");
    advanceOthers(s,1,round);
    const auto one=poisonLoss(s.other);
    const auto oneMax=s.other->getMaxHealth();
    check(s.other->getCount()==37&&s.other->getFirstHPleft()==11,"poison altered wound");
    check(s.play(BattleAction::makeDefend(s.other)),"cannot move past exposed turn");
    std::cout<<"POISON "<<stage<<" value="<<one<<"/"<<poisonLoss(s.other)<<" maximum="<<oneMax<<"/"<<s.other->getMaxHealth()<<std::endl;
    check(one==-20&&s.other->getMaxHealth()==24,"poison did not progress after the first action");
}
static void reference(const std::string&stage) {
    for(bool up:{false,true})for(auto side:{AT,DF}){
        Scenario s(up,"core:monk",true,side,37);
        s.server.trace=false;s.prepare(19);
        check(spell(s,s.actor,71,{spells::Destination(s.other)},true),"poison control failed");
        resumed(s,1,stage+" "+(up?"up":"base")+(side==AT?" L":" R"));
    }
    done("Poison next activation without a bite, "+stage);
}
static void probe(bool up,BattleSide side,int id,int rounds) {
    Scenario s(up,"core:monk",true,side,37);
    s.server.trace=false;
    s.prepare(19);
    auto *defender=s.other;
    const auto sid=SpellID(id);
    const auto spell=sid.toSpell();
    const auto spellName=spell->getJsonKey();
    // A friendly guard supplies beneficial spells. The attacker applies ailments.
    const auto positive=id==29||id==34||id==43||id==46||id==48||id==53||id==58;
    spells::AbilityCaster caster(positive?s.battle.getStack(3):s.actor,0);
    spells::BattleCast cast(&s.battle,&caster,spells::Mode::PASSIVE,spell);
    cast.setSpellLevel(0);
    cast.setEffectPower(1);
    cast.setEffectDuration(rounds);
    spells::Target target{spells::Destination(defender)};
    check(spell->battleMechanics(&cast)->canBeCastAt(target),"cannot apply "+spellName);
    cast.cast(s.game.spellcastEnvironment(),target);
    const auto active=Selector::source(BonusSource::SPELL_EFFECT,BonusSourceID(sid));
    auto timeLeft=[&](){
        auto effect=defender->getFirstBonus(active);
        return effect?int(effect->turnsRemain):0;
    };
    const int start=timeLeft();
    check(start>0,"no effect from "+spellName);
    const auto maximum=defender->getMaxHealth();
    const auto first=defender->getFirstHPleft();
    const auto total=defender->getAvailableHealth();
    const auto slot=defender->unitSlot();
    const auto above=s.actor->getAvailableHealth();
    const auto attack=defender->getAttack(false),defence=defender->getDefense(false);
    const auto home=defender->getPosition();
    check(first>0&&first<=maximum&&defender->getCount()==37,"bad wound before bite");
    check(s.play(s.bite()),"order failed");
    auto intact=[&](){
        check(s.battle.battleGetUnitByID(1)==defender&&defender->unitSlot()==slot,"new or detached stack");
        check(defender->getCount()==37&&defender->getFirstHPleft()==first&&defender->shots.available()==11,"changed front HP, count or shots");
        check(above==s.actor->getAvailableHealth()&&!s.server.strikes,"reflected or dealt damage");
        check(defender->getAvailableHealth()==36*defender->getMaxHealth()+first,"aggregate health disagrees with front HP");
    };
    missing(s);intact();
    advanceOthers(s,0,2);
    missing(s);intact();
    const auto middle=timeLeft();
    check(middle==std::max(0,start-1),"wrong duration on first normal turn");
    advanceOthers(s,0,3);intact();
    const auto left=timeLeft();
    const auto now=defender->getMaxHealth();
    check(left==std::max(0,start-2),"wrong duration on second normal turn");
    check(!defender->isGhost()&&defender->getPosition()==home,"wrong release");
    if(left) {
        check(now==maximum&&defender->getAvailableHealth()==total,"an unexpired maximum-HP effect changed");
        check(defender->getAttack(false)==attack-6&&defender->getDefense(false)==defence-3,"weakened a spell contribution");
    } else {
        check(now==30,"maximum HP did not return with expiry");
        check(defender->getAttack(false)==6&&defender->getDefense(false)==4,"unexpected unbuffed skills");
    }
    std::cout<<"DURATION "<<(up?"Copperjaw":"Devourer")<<" "<<(side==AT?"L":"R")<<" "<<spellName
             <<" turns="<<start<<"/"<<middle<<"/"<<left<<" front="<<first
             <<" max="<<maximum<<"/"<<now<<" hp="<<total<<"/"<<defender->getAvailableHealth()
             <<" A/D="<<attack<<"/"<<defence<<" -> "<<defender->getAttack(false)<<"/"<<defender->getDefense(false)<<std::endl;
    // Poison progresses only at the target's activation. It must resume afterwards.
    if(id==71&&left) {
        resumed(s,3,"release "+std::string(up?"up":"base")+(side==AT?" L":" R"));
    }
}
static void sweep() {
    for(int id:{71,75,29,34,43,45,46,48,53,54,58,62,70,73,74}) {
        for(int duration:{1,5}){
            try{
                for(bool up:{false,true})for(auto side:{AT,DF})probe(up,side,id,duration);
                done(SpellID(id).toSpell()->getJsonKey()+" duration "+std::to_string(duration)+" both sides, both machines");
            }catch(const std::exception&e) {
                ++failures;
                std::cout<<"FAILED "<<SpellID(id).toSpell()->getJsonKey()<<" duration "<<duration<<" "<<e.what()<<std::endl;
            }
        }
    }
}
}
