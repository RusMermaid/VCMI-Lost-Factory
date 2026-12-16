// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
#include "lib/callback/GameRandomizer.h"
#include "lib/bonuses/Bonus.h"
#include "lib/bonuses/BonusList.h"
static void advanceOthers(Scenario&s,int id,int round){
    for(int k=0;k<26 && (s.battle.activeStack!=id||s.battle.getRound()!=round);k++){
        auto u=s.battle.battleActiveUnit();
        check(u&&s.battle.getRound()<=round,"missed activation");
        check(!u->isGhost(),"ghost received turn");
        check(s.play(BattleAction::makeDefend(u)),"couldn't end extra activation");
    }
    check(s.battle.activeStack==id&&s.battle.getRound()==round,"could not reach turn");
}
static int blocked(BattleSide side,int seed=701,bool upgrade=true,bool trace=true){
    Scenario s(upgrade,"core:monk",true,side);
    s.game.randomizer->setSeed(seed);
    s.server.trace=trace;
    auto blocker=s.battle.getStack(3);
    s.prepare();
    Hex origin=s.other->getPosition();
    check(s.play(s.bite()),"swallow");
    missing(s);
    check(s.battle.activeStack==3,"blocking stack is not active");
    check(s.play(BattleAction::makeMove(blocker,origin)),"move into empty hex");
    check(blocker->getPosition()==origin,"blocker displaced");
    missing(s);
    check(s.battle.getRound()==2&&s.battle.activeStack==0,"activation 1");
    advanceOthers(s,0,3);
    s.report();
    auto place=s.other->getPosition();
    check(!s.other->isGhost()&&place.isAvailable(),"captive missing at release");
    check(blocker->getPosition()==origin,"blocked return overwritten");
    check(Hex::getDistance(origin,place)==1,"returned too far");
    check(s.actor->getPosition()!=place && s.actor->occupiedHex()!=place,"holder overwritten");
    check(s.other->getAvailableHealth()==1103&&s.other->shots.available()==11,"wound or ammo");
    std::cout<<"PLACEMENT seed="<<seed<<" origin="<<origin.toInt()<<" blocked by="<<blocker->unitId()<<" release="<<place.toInt()<<std::endl;
    if(trace)done("vacant hex accepts actual move, then a seeded choice among nearest legal cells");
    return place.toInt();
}
static void releaseDraws(){
    for(const bool upgrade:{false,true})for(const auto side:{AT,DF}){
        std::map<int,int> histogram;
        for(int j=0;j<67;++j){
            int seed=701+j*167;
            int cell=blocked(side,seed,upgrade,false);
            check(cell==blocked(side,seed,upgrade,false),"tie did not replay on seed");
            ++histogram[cell];
        }
        check(histogram.size()==5,"expected five equally close outcomes");
        std::cout<<"DISTRIBUTION "<<(upgrade?"Copperjaw ":"Devourer ")<<(side==AT?"L":"R")<<" trials=67 replay=67";
        for(const auto &kv:histogram)std::cout<<" hex"<<kv.first<<"="<<kv.second;
        std::cout<<std::endl;
        done("all five free nearest cells reached and matching replays");
        // Deliberately force one external displacement to another row. The
        // separate carry tests below use regular player movement instead.
        Scenario forced(upgrade,"core:monk",false,side);
        forced.prepare();
        check(forced.play(forced.bite()),"external displacement setup");
        const int d=side==AT?1:-1;
        forced.actor->setPosition(Hex(8-d,4));
        advanceOthers(forced,0,3);
        check(forced.other->getPosition()==Hex(8,4)&&!forced.other->isGhost(),"lost original relative place");
        check(forced.other->getAvailableHealth()==1103&&forced.other->shots.available()==11,"wound or shot changed");
        done("forced holder displacement preserves position relative to holder and front HP");
    }
}
static bool spell(Scenario&s,CStack*caster,int id,spells::Target target,bool execute=false,int amount=45){
    auto magic=SpellID(id).toSpell();
    spells::AbilityCaster proxy(caster,0);
    spells::BattleCast cast(&s.battle,&proxy,spells::Mode::PASSIVE,magic);
    cast.setSpellLevel(0);cast.setEffectPower(1);cast.setEffectDuration(4);cast.setEffectValue(amount);
    bool legal=magic->battleMechanics(&cast)->canBeCastAt(target);
    std::cout<<"SPELL "<<magic->getJsonKey()<<" test="<<legal<<" applied="<<(legal&&execute)<<std::endl;
    if(legal&&execute)cast.cast(s.game.spellcastEnvironment(),target);
    return legal;
}
static void areas(){
    Scenario s(true,"core:monk",true);
    s.prepare();
    auto p=s.other->getPosition();
    check(s.play(s.bite()),"area swallow");
    missing(s);
    auto enemy=s.battle.getStack(3);
    int64_t start=s.actor->getAvailableHealth();
    check(!spell(s,s.actor,15,{spells::Destination(p)}),"magic arrow hits empty cell");
    check(!spell(s,enemy,41,{spells::Destination(p)}),"bless reaches empty cell");
    check(spell(s,s.actor,21,{spells::Destination(p)},true),"fireball rejected");
    check(s.actor->getAvailableHealth()<start,"no explosion");
    check(s.other->getAvailableHealth()==1103&&s.other->isGhost(),"Fireball harmed captive");
    auto hp=s.actor->getAvailableHealth();
    check(spell(s,s.actor,26,{spells::Destination()},true),"armageddon rejected");
    check(s.actor->getAvailableHealth()<hp,"no global damage");
    check(s.other->getAvailableHealth()==1103&&s.other->isGhost(),"Armageddon harmed captive");
    s.report();
    done("empty hex cannot be targeted by direct magic, Fireball and Armageddon hurt holder only");
}
static void teleport(){
    Scenario s(true,"core:monk",true,AT,37,"core:pixie");
    s.prepare();
    auto move=spells::Target{spells::Destination(s.actor),spells::Destination(Hex(3,5))};
    check(spell(s,s.actor,63,move),"teleport precondition");
    check(s.play(s.bite()),"teleport swallow");missing(s);
    bool direct=spell(s,s.actor,63,{spells::Destination(s.actor)});
    bool both=spell(s,s.actor,63,move);
    if(both)spell(s,s.actor,63,move,true);
    check(s.actor->getPosition()==Hex(7,5)&&!direct,"teleport while held");
    advanceOthers(s,0,3);s.report();
    check(spell(s,s.actor,63,move),"movement lock after release");
    done("Teleport blocked only while carrying");
}
static void killed(){
    Scenario s(true,"core:monk",true,AT,37,"core:pikeman",1);
    s.prepare();
    int64_t hp=259;s.actor->damage(hp);
    auto orig=s.other->getPosition();
    check(s.play(s.bite()),"first melee");missing(s);
    advanceOthers(s,3,1);
    auto foe=s.battle.getStack(3);
    auto hit=BattleAction::makeMeleeAttack(foe,s.actor->getPosition(),Hex(7,6));
    check(s.play(hit),"death blow rejected");
    s.report();
    check(!s.actor->alive(),"holder survived death test");
    check(s.other->getPosition()==orig&&s.other->isValidTarget(false)&&!s.other->isGhost(),"death did not release");
    check(s.other->getAvailableHealth()==1103&&s.other->shots.available()==11,"lost resources");
    done("lethal melee immediately frees captive");
}
static void repeated(){
    Scenario s(true,"core:monk",true);
    s.prepare();
    check(s.play(s.bite()),"initial action");missing(s);
    auto foe=s.battle.getStack(3);
    check(s.battle.activeStack==3,"enemy turn");
    check(s.play(BattleAction::makeMeleeAttack(foe,s.actor->getPosition(),Hex(7,6))),"enemy attack");
    check(s.server.strikes==2&&foe->getAvailableHealth()<67*10&&!foe->isGhost(),"no in-place retaliation");
    check(s.battle.getRound()==2&&s.battle.activeStack==0,"wrong order");
    auto original=s.actor->getPosition();int before=s.server.strikes;
    auto bite=BattleAction::makeMeleeAttack(s.actor,foe->getPosition(),original);
    check(s.validate(bite)&&s.play(bite),"in-place attack");
    check(s.server.strikes>before&&!foe->isGhost(),"second swallow");
    check(s.actor->getPosition()==original,"unexpected step");
    advanceOthers(s,0,3);s.report();
    check(!s.other->isGhost()&&s.other->getAvailableHealth()==1103,"lost first captive");
    done("held in-place melee and retaliation, no capture on revenge and no second captive");
}
static void denied(const std::string&key){
    Scenario s(true,key,true);
    auto hp=s.other->getAvailableHealth();check(s.issue(s.bite()),"standard melee");
    s.report();
    check(s.server.strikes>0&&!s.other->isGhost()&&s.other->getAvailableHealth()<hp,"ineligible capture");
    done("ordinary melee against "+key);
}
static void lockstep(){
    Scenario s(true,"core:monk",true,AT,37,baseKey);
    s.prepare();
    auto partner=s.battle.getStack(2);auto spare=s.battle.getStack(3);
    auto orig=s.other->getPosition();
    check(s.play(s.bite()),"1st holder");missing(s);
    check(s.battle.activeStack==2,"second holder activation");
    check(!s.validate(BattleAction::makeMeleeAttack(partner,orig,partner->getPosition())),"double booking");
    auto attack=BattleAction::makeMeleeAttack(partner,spare->getPosition(),Hex(8,7));
    check(s.validate(attack)&&s.play(attack),"2nd holder");s.report();
    check(s.other->isGhost()&&spare->isGhost()&&partner->getMovementRange()>0,"both not captive");
    check(!s.battle.battleIsFinished().has_value(),"false win, 2 holders");
    advanceOthers(s,0,3);
    check(!s.other->isGhost()&&spare->isGhost(),"release not staggered");
    advanceOthers(s,2,3);
    check(!spare->isGhost()&&spare->getCount()==67,"second not released");
    done("independent holders, shared target rejected, simultaneous captures, second holder waits for its own turn");
}
static void chance(int probability){
    std::string rolls;
    const int n=(probability==0||probability==100)?12:180;
    for(int series=0;series<2;series++){
        int hits=0;
        std::string trace;
        for(int i=0;i<n;i++){
            Scenario s(i%2==0,"core:monk",false,i%4<2?AT:DF,1+(i%3)*3000,"",1);
            s.game.randomizer->setSeed(150013+i*487);
            s.server.trace=false;
            auto hp=s.other->getAvailableHealth();
            check(s.issue(s.bite()),"seeded roll");
            if(s.other->isGhost()){
                hits++;trace+='Y';check(hp==s.other->getAvailableHealth()&&s.server.strikes==0,"capture damage");
            }else{
                trace+='.';check(s.server.strikes>0&&hp>s.other->getAvailableHealth(),"miss did not strike");
            }
        }
        std::cout<<"ROLLS p="<<probability<<" n="<<n<<" hits="<<hits<<" series="<<series<<" "<<trace<<std::endl;
        if(probability==0)check(hits==0,"nonzero at 0");
        else if(probability==100)check(hits==n,"miss at 100");
        else check(hits>0&&hits<n,"no variation");
        if(!series)rolls=trace;else check(rolls==trace,"seed not deterministic");
    }
    done("seed replay, hit substitutes for strike and failure deals regular damage");
}
static int failures=0;
template<class F>static void measure(std::string name,F f){
    std::cout<<"TEST "<<name<<std::endl;
    try{f();}catch(const std::exception&e){failures++;std::cout<<"FAIL "<<name<<" "<<e.what()<<std::endl;}
}
static void pressureSuites(){
    measure("clock",[]{clockProbe(false,false);});
    measure("wait",[]{clockProbe(true,false);});
    measure("right_base",[]{clockProbe(true,false,false,DF);});
    measure("caster",[]{clockProbe(false,false,true,AT,"core:ogreMage");});
    measure("double",[]{denied("core:centaur");});
    measure("undead",[]{clockProbe(true,false,false,AT,"core:zombieLord");});
    measure("fire",[]{clockProbe(true,false,true,DF,"core:fireElemental");});
    measure("construct",[]{clockProbe(false,false,true,AT,"core:ironGolem");});
    measure("occupied",[]{blocked(AT);});
    measure("mirror",[]{blocked(DF);});
    measure("death",killed);
    measure("extra",repeated);
    measure("multiple",lockstep);
    measure("area",areas);
    measure("teleport",teleport);
    measure("certain",[]{chance(100);});
}
