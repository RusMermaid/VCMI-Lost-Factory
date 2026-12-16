// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
// Exercise the same stats used for both combat calculations and the HUD.
// No changes to the engine, retail data or stock scripts are used here.
static void penalty(bool upgraded,BattleSide from,bool extra){
    Scenario s(upgraded,"core:monk",false,from);
    s.prepare();
    if(extra){
        Bonus a=flag(BonusType::PRIMARY_SKILL,8);
        a.subtype=BonusSubtypeID(PrimarySkill::ATTACK);
        a.source=BonusSource::CREATURE_ABILITY;
        Bonus d=flag(BonusType::PRIMARY_SKILL,8);
        d.subtype=BonusSubtypeID(PrimarySkill::DEFENSE);
        d.source=BonusSource::CREATURE_ABILITY;
        a.sid=d.sid=BonusSourceID(creature("core:monk")->getId());
        Bonus ha=a,hd=d;
        ha.source=hd.source=BonusSource::HERO_BASE_SKILL;
        ha.val=20;hd.val=17;
        ha.sid=hd.sid=BonusSourceID(ObjectInstanceID(1));
        s.battle.addUnitBonus(1,{a,d,ha,hd});
    }
    int attack=s.other->getAttack(false),defense=s.other->getDefense(false);
    check(attack==(extra?40:12)&&defense==(extra?32:7),"unexpected starting stats");
    std::cout<<"STACK "<<(upgraded?"Copperjaw":"Devourer")<<" side="<<(from==AT?"L":"R")<<" added="<<extra
             <<" starting values "<<attack<<"/"<<defense<<std::endl;
    Hex pos=s.other->getPosition();
    for(int k=0;k<4;k++){
        auto a=s.other->getAttack(false),d=s.other->getDefense(false);
        check(s.play(s.bite()),"Devour");
        missing(s);
        check(s.other->getAttack(false)==a&&s.other->getDefense(false)==d,"changed before release");
        check(s.play(BattleAction::makeDefend(s.actor)),"normal turn");
        auto *same=s.battle.battleGetUnitByID(1);
        check(same==s.other&&same->getPosition()==pos&&!same->isGhost(),"unit identity");
        const int expectedA=extra?(k==0?30:25):(k==0?6:3);
        const int expectedD=extra?(k==0?25:21):(k==0?4:2);
        for(bool ranged:{true,false}){
            int atk=same->getAttack(ranged),def=same->getDefense(ranged);
            std::cout<<"PENALTY swallow="<<k+1<<" ranged="<<ranged<<" attack="<<atk<<" defense="<<def<<" hp="<<same->getAvailableHealth()<<" shots="<<s.other->shots.available()<<std::endl;
            check(atk==expectedA&&def==expectedD,"wrong penalty or cap");
        }
        check(same->getAvailableHealth()==1103&&s.other->shots.available()==11&&s.other->getCount()==37,"count, HP or ammo changed");
        if(k==0){
            check(spell(s,s.other,35,{spells::Destination(pos)},true),"friendly Dispel");
            check(turns(s.other)==-1,"Dispel should remove the ordinary Bless");
            check(same->getAttack(false)==expectedA&&same->getDefense(false)==expectedD,"ordinary Dispel removed penalty");
        }
    }
    Scenario fresh(upgraded,"core:monk",false,from);
    check(fresh.other->getAttack(false)==12&&fresh.other->getDefense(false)==7,"penalty leaked to new battle");
    done("50% on release, 75% on second, third and fourth, HP and ammo intact, Dispel and new battle");
}
static void pressureLoss(){
    for(bool up:{false,true})for(auto side:{AT,DF})for(bool extra:{false,true})
        measure("Devour penalty",[&]{penalty(up,side,extra);});
    for(bool up:{false,true}){
        measure("Devour on death",[&]{
            Scenario s(up,"core:monk",true,AT,37,"core:pikeman",1);
            s.prepare();
            Hex pos=s.other->getPosition();int atk=s.other->getAttack(false),def=s.other->getDefense(false);
            check(s.play(s.bite()),"swallow target");missing(s);
            auto foe=s.battle.getStack(3);
            check(spell(s,foe,15,{spells::Destination(s.actor)},true,1700),"Magic Arrow");
            s.game.battles->flushPendingEvents(s.battle);
            check(!s.actor->alive()&&!s.other->isGhost()&&s.other->getPosition()==pos,"dead holder release");
            check(s.other->getAvailableHealth()==1103&&s.other->shots.available()==11,"injury or healing");
            check(s.other->getAttack(false)==(atk+1)/2&&s.other->getDefense(false)==(def+1)/2,"missing half penalty on death");
            done("immediate release at original relative position on holder death and half Attack and Defense");
        });
    }
}
