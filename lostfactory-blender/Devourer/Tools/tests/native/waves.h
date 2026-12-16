// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
// Compare the game's unmodified expert mass spells before and during a hold.
// The injured Pikemen beside the target are a visible positive control.
// The command path is the ordinary BattleActionProcessor for the capture.
// The expert spell itself uses an ability caster and the native spell processor.
namespace massChecks {
static int turnCount(const CStack* st,SpellID id) {
    auto effect=st->getFirstBonus(Selector::source(BonusSource::SPELL_EFFECT,BonusSourceID(id)));
    return effect?effect->turnsRemain:0;
}
static void apply(Scenario &s,CStack *caster,const std::string &name){
    const auto *object=mineSpell("core:"+name).toSpell();
    check(object!=nullptr,"missing mass spell "+name);
    spells::AbilityCaster proxy(caster,0);
    spells::BattleCast cast(&s.battle,&proxy,spells::Mode::PASSIVE,object);
    cast.setSpellLevel(3);cast.setEffectPower(3);cast.setEffectDuration(6);
    spells::Target aim{spells::Destination()};
    check(object->battleMechanics(&cast)->canBeCastAt(aim),"expert spell rejected "+name);
    cast.cast(s.game.spellcastEnvironment(),aim);
}
static void checkCase(bool up,BattleSide side,const std::string&name,bool friendly,bool hide){
    Scenario s(up,"core:monk",true,side,37,"core:pikeman");
    s.server.trace=false;
    s.prepare(19);
    auto *target=s.other;
    auto *control=s.battle.getStack(3);
    auto *opponent=s.battle.getStack(2);
    const auto start=target->getPosition();
    const auto id=mineSpell("core:"+name);
    const auto bless=SpellID(41);
    s.bless(control);
    int64_t n=3;
    control->damage(n);
    const auto pikeHP=control->getAvailableHealth();
    check(control->getFirstHPleft()==7&&target->getFirstHPleft()==11,"mass test precondition");
    if(hide){
        check(s.play(s.bite()),"mass bite failed");
        missing(s);
    }
    const auto old=turnCount(target,bless);
    check(old>0&&turnCount(control,bless)>0,"Bless expired before mass cast");
    const auto oldAtk=target->getAttack(false);
    const auto oldDef=target->getDefense(false);
    apply(s,friendly?control:opponent,name);
    if(name=="cure"){
        check(control->getAvailableHealth()==pikeHP+3,"mass cure did not heal control");
        check(target->getFirstHPleft()==(hide?11:30),"Cure effect on Monk");
    }else if(name=="dispel"){
        check(!turnCount(control,bless),"Pikeman still blessed");
        check(turnCount(target,bless)==(hide?old:0),"Dispel effect on Monk");
    }else{
        check(turnCount(control,id)>0,"mass cast missed control "+name);
        check((turnCount(target,id)>0)==!hide,"wrong Monk targeting "+name);
    }
    if(hide){
        missing(s);
        check(turnCount(target,bless)==old,"removed Bless from captive");
        check(target->getAttack(false)==oldAtk&&target->getDefense(false)==oldDef,"changed captive's skills");
        check(target->getCount()==37&&target->shots.available()==11&&target->getAvailableHealth()==1091,"captive damaged or healed");
        check(s.battle.getRound()==1,"unexpected first round");
        advanceOthers(s,0,2);missing(s);
        advanceOthers(s,0,3);
        check(!target->isGhost()&&target->getPosition()==start&&s.battle.battleGetUnitByID(1)==target,"did not release original Monk");
        check(target->getCount()==37&&target->shots.available()==11&&target->getAvailableHealth()==1091,"HP drift after mass spell");
        check(turnCount(target,bless)==old-2,"wrong duration after mass spell");
        check(target->getAttack(false)==6&&target->getDefense(false)==4,"buff changed release penalty");
        if(name=="dispel") {
            apply(s,control,name);
            check(!turnCount(target,bless)&&target->getAttack(false)==6&&target->getDefense(false)==4,"Dispel removed lasting penalty");
        }
    }
    std::cout<<"MASS "<<(up?"Copperjaw":"Devourer")<<" "<<(side==AT?"L":"R")<<" "<<name
             <<" captive="<<hide<<" count="<<target->getCount()<<" front="<<target->getFirstHPleft()
             <<" shots="<<target->shots.available()<<" oldBless="<<old
             <<" finalBless="<<turnCount(target,bless)<<std::endl;
}
static void testAll(){
    for(bool good:{true,false}){
        const std::vector<std::string> names=good?
          std::vector<std::string>{"shield","airShield","protectAir","stoneSkin","bloodlust","prayer","haste","cure","dispel"}:
          std::vector<std::string>{"weakness","slow","curse","misfortune"};
        for(const auto &name:names){
            measure("mass "+name,[&]{
                for(bool up:{false,true})for(auto side:{AT,DF})for(bool hide:{false,true})checkCase(up,side,name,good,hide);
                done("expert "+name+" on the visible control, paired baseline and both captors L/R");
            });
        }
    }
}
}
