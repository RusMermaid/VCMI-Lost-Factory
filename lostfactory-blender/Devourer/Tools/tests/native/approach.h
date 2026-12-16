// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
// A second, explicitly scripted experiment. Six machines have three rounds to
// approach ten Titans from the opposite end. Wide screens can deny attack
// destinations. They occupy real tiles and defend in place. No custom combat
// or RNG calculations enter this test.
struct ApproachTrial
{
    int engaged=0, successful=0, tries=0, attackersLost=0;
    int shots=0, melee=0, defended=0, moved=0, damage=0, second=0, third=0;
};

// In a separate run, two rear groups save their shots for a holding
// machine. Both use the real available firing lines and initiative order.
// This isolates what focused fire does to a two-activation hold.
struct Response {
    int died=0, survived=0, attempts=0, opportunities=0;
    int single=0, loneDied=0, beforeFirst=0, activations=0, blocked=0;
};
static void respond(Scenario& s,int holder,int on,int hp,Response& tally,const std::set<int>& gunners)
{
    auto& battle=s.battle;
    auto *machine=battle.getStack(holder);
    const bool lone=machine->getCount()==1;
    tally.single+=lone;
    int n=0,acts=0,attacks=0;
    while(s.other->isGhost()){
        check(++n<=32,"hold exceeded expected activations");
        auto *u=battle.battleActiveUnit();
        check(u&&!u->isGhost()&&machine->alive()&&battle.getRound()<=on+2,"counter turn");
        const int id=u->unitId();
        if(id==holder){
            ++acts;
            check(battle.getRound()==on+1&&machine->getMovementRange()==machine->unitType()->getMovementRange(),"holder activation");
        }
        if(gunners.count(id)){
            ++tally.opportunities;
            auto shot=BattleAction::makeRangedAttack(u,machine);
            if(s.validate(shot)){
                auto prior=machine->getAvailableHealth();
                check(s.play(shot)&&machine->getAvailableHealth()<prior,"support fire rejected");
                ++attacks;
                if(!machine->alive())check(!s.other->isGhost(),"death left a captive");
                continue;
            }
            // Occupied firelines never get an artificial line of sight.
            ++tally.blocked;
        }
        check(s.play(BattleAction::makeDefend(u)),"holding line");
    }
    if(machine->alive()){
        check(battle.activeStack==holder&&battle.getRound()==on+2&&acts==1,"early release while alive");
        ++tally.survived;
    }else{
        ++tally.died;
        tally.loneDied+=lone;
        tally.beforeFirst+=acts==0;
    }
    tally.attempts+=attacks;
    tally.activations+=acts;
    check(s.other->getAvailableHealth()==hp&&s.other->getAttack(false)==12,"captive HP or attack after fire");
}

static void marchTrial(bool up,int split,bool screen,int seed,BattleSide from,ApproachTrial& out,Response *reply=nullptr)
{
    const auto enemySide=from==AT?DF:AT;
    const int d=from==AT?1:-1;
    Scenario s(up,"core:titan",false,from,10,"",6/split);
    s.game.randomizer->setSeed(seed);
    s.server.trace=false;
    auto &battle=s.battle;
    const int edge=8-6*d;
    const Hex target(8+7*d,5);
    const int lanes[7][6]={{},{5},{3,7},{2,5,8},{},{},{0,2,4,6,8,10}};
    const int slots[]={4,0,1,2,3,5};
    battle.moveUnit(0,Hex(edge,lanes[split][0]));
    battle.moveUnit(1,target);
    std::vector<CStack*> teams{s.actor};
    int next=2;
    auto add=[&](const std::string &species,int number,BattleSide side,int slot,const Hex &cell) {
        battle.generateNewStack(next,CStackBasicDescriptor(creature(species),number),side,SlotID(slot),cell);
        auto *stack=battle.getStack(next++);
        stack->localInit(&battle);
        return stack;
    };
    for(int i=1;i<split;++i)
        teams.push_back(add(up?upKey:baseKey,6/split,from,slots[i],Hex(edge,lanes[split][i])));
    // Prevent the empty-army path if the last machine is shot. The reserve
    // remains in the rear and never moves, attacks or becomes a target.
    const auto *reserve=add("core:dwarf",1,from,6,Hex(edge-d,9));
    if(screen) {
        add("core:centaur",12,enemySide,0,Hex(8+6*d,4));
        add("core:centaur",12,enemySide,1,Hex(8+6*d,6));
    }
    std::set<int> gunners;
    if(reply){
        check(!screen,"separate scenario");
        for(int y:{0,10}){
            auto *g=add("core:zealot",14,enemySide,y?1:0,Hex(8+7*d,y));
            gunners.insert(g->unitId());
        }
    }
    std::set<int> taken;
    for(auto &unit:battle.stacks) {
        auto front=unit->getPosition();
        check(front.isAvailable()&&taken.insert(front.toInt()).second,"overlapping front");
        if(unit->doubleWide()) {
            auto rear=unit->occupiedHex();
            check(rear.isAvailable()&&taken.insert(rear.toInt()).second,"overlapping rear");
        }
    }
    check(int(taken.size())==2*split+2+(screen?4:0)+(reply?2:0),"unexpected opening footprint");
    battle.activeStack=1; // fastest stack, the defending Titans
    int contacts=0,holder=-1,on=0,hp=3000,acts=0,attackers=6;
    for(;;) {
        attackers=0;
        for(auto *m:teams) if(m->alive())attackers+=m->getCount();
        hp=s.other->getAvailableHealth();
        if(!attackers||holder>=0||battle.getRound()>3)break;
        check(++acts<=48,"turn loop");
        const auto *active=battle.battleActiveUnit();
        check(active&&!active->isGhost(),"invalid action source");
        if(active==s.other) {
            // Shoot the nearest machine. If engaged, respond in place.
            auto range=[&](const auto *m) {
                return std::min(Hex::getDistance(target,m->getPosition()),Hex::getDistance(target,m->occupiedHex()));
            };
            CStack *enemy=nullptr;
            for(auto *m:teams)if(m->alive()&&(!enemy||range(m)<range(enemy)))enemy=m;
            check(enemy,"no opponent");
            if(range(enemy)==1) {
                auto spot=Hex::getDistance(target,enemy->getPosition())==1?enemy->getPosition():enemy->occupiedHex();
                auto order=BattleAction::makeMeleeAttack(active,spot,target);
                check(s.validate(order)&&s.play(order),"Titan adjacent response");
                ++out.melee;
            }else{
                auto order=BattleAction::makeRangedAttack(active,enemy);
                check(s.validate(order)&&s.play(order),"Titan ranged response");
                ++out.shots;
            }
        }else if(active==reserve||active->unitSide()!=from) {
            check(s.play(BattleAction::makeDefend(active)),"reserve or screen");
        }else{
            auto old=active->getPosition();
            auto rank=[&](const Hex& h) {
                return std::make_tuple(int(Hex::getDistance(h,target)),std::abs(h.getY()-5),int(Hex::getDistance(old,h)),h.toInt());
            };
            auto dest=old;
            for(auto h:battle.battleGetAvailableHexes(active,true))
                if(rank(h)<rank(dest)) dest=h;
            if(Hex::getDistance(dest,target)==1) {
                int id=active->unitId();
                int r=battle.getRound();
                auto order=BattleAction::makeMeleeAttack(active,target,dest);
                check(s.validate(order)&&s.play(order),"contact after movement");
                ++contacts;
                if(s.other->isGhost()) {
                    holder=id;
                    on=r;
                    check(hp==s.other->getAvailableHealth()&&s.server.bites.size()==1,"capture damaged Titans");
                } else {
                    check(s.other->getAvailableHealth()<hp&&s.server.bites.empty(),"ordinary bite did not resolve");
                }
            }else if(dest!=old){
                auto order=BattleAction::makeMove(active,dest);
                check(s.validate(order)&&s.play(order),"approach failed");
                ++out.moved;
            }else{
                check(s.play(BattleAction::makeDefend(active)),"blocked advance failed");
                ++out.defended;
            }
        }
    }
    check(reserve->getCount()==1&&reserve->getPosition()==Hex(edge-d,9),"reserve participated");
    out.engaged+=contacts>0;
    out.tries+=contacts;
    out.attackersLost+=6-attackers;
    out.damage+=3000-hp;
    if(holder>=0) {
        check(on>=2&&on<=3,"unexpected round");
        out.successful++;
        out.second+=on==2;
        out.third+=on==3;
        if(reply)respond(s,holder,on,hp,*reply,gunners);
        else advanceOthers(s,holder,on+2);
        check(!s.other->isGhost()&&s.battle.battleGetUnitByID(1)==s.other&&s.other->getPosition()==target&&
              s.other->getAvailableHealth()==hp,"march return identity");
    }
}
static void approach(int count)
{
    check(count>0&&count<=1000,"count");
    for(bool up:{false,true})for(bool screen:{false,true})for(int n:{1,2,3,6}) {
        std::string id=std::string(up?"Copperjaw":"Devourer")+(screen?" screened ":" clear ")+std::to_string(n);
        measure(id,[&]{
            ApproachTrial out;
            for(int k=0;k<count;k++) {
                if(k%50==0)std::cout<<"MARCH "<<id<<" "<<k<<std::endl;
                marchTrial(up,n,screen,314219+487*k,k%2?DF:AT,out);
            }
            check(out.shots>=count&&out.moved>=count,"no approach");
            std::cout<<"APPROACH "<<id<<" n="<<count<<" firstcontact="<<out.engaged<<" captures="<<out.successful
                     <<" round2="<<out.second<<" round3="<<out.third<<" attacks="<<out.tries<<" losses="<<out.attackersLost
                     <<" damage="<<out.damage<<" shots="<<out.shots<<" melee="<<out.melee
                     <<" moves="<<out.moved<<" stands="<<out.defended<<std::endl;
            done(id+" move, engage, verify losses and account for the original ID");
        });
    }
}


static void response(int count){
    check(count>0&&count<=1000,"count");
    for(bool up:{false,true})for(int n:{1,2,3,6}){
        const std::string id=std::string(up?"Copperjaw":"Devourer")+" guard "+std::to_string(n);
        measure(id,[&]{
            ApproachTrial out;
            Response r;
            for(int k=0;k<count;k++){
                if(k%50==0)std::cout<<"REPLY "<<id<<" "<<k<<std::endl;
                marchTrial(up,n,false,314219+487*k,k%2?DF:AT,out,&r);
            }
            check(r.died+r.survived==out.successful,"outcome total");
            check(r.activations==out.successful-r.beforeFirst,"first activation count");
            check(r.attempts+r.blocked==r.opportunities,"support totals");
            std::cout<<"RESPONSE "<<id<<" n="<<count<<" contact="<<out.engaged<<" captured="<<out.successful
                     <<" single="<<r.single<<" singleDead="<<r.loneDied<<" alive="<<r.survived
                     <<" early="<<r.died<<" beforeFirst="<<r.beforeFirst<<" shots="<<r.attempts
                     <<" blocked="<<r.blocked<<std::endl;
            done(id+" focused fire and release with preserved ID, HP and half Attack");
        });
    }
}
