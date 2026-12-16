// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
// Control for the handling cost of a slow ground unit. Equal numbers of the
// eight tier sevens receive the same basic orders through the server. No hero,
// optional spells, repair, obstacles, wait, collateral victims or support.
// The rear Dwarves preserve the session if the last active stack dies.
namespace exchanges {
struct Totals {
    int n=0, ownTotal=0, opposingTotal=0;
    int first=0, third=0, stagger=0, reach=0, strikes=0, response=0;
    int lost=0, stopped=0, caught=0, bites=0, remaining=0, opponent=0;
    int64_t health=0, opposingHealth=0;
};
static void run(Scenario &s, bool canBite, BattleSide side, int seed, Totals& result){
    s.server.trace=false;
    s.game.randomizer->setSeed(seed);
    auto &b=s.battle;
    int dir=side==AT?1:-1;
    Hex own(8-6*dir,5),other(8+6*dir,5);
    b.moveUnit(0,own);
    b.moveUnit(1,other);
    for(int id:{2,3}){
        const int edge=id==2?-7*dir:7*dir;
        auto team=id==2?side:(side==AT?DF:AT);
        b.generateNewStack(id,CStackBasicDescriptor(creature("core:dwarf"),1),team,SlotID(6),Hex(8+edge,id==2?0:10));
        b.getStack(id)->localInit(&b);
    }
    auto *a=s.actor,*d=s.other;
    check(a->doubleWide() && a->getMovementRange()==a->unitType()->getMovementRange(),"unexpected speed modifier");
    if(result.n==0) {
        result.ownTotal=a->getAvailableHealth();
        result.opposingTotal=d->getAvailableHealth();
    }
    ++result.n;
    b.activeStack=-1;
    std::vector<battle::Units> order;
    b.battleGetTurnOrder(order,1,1);
    check(!order.empty()&&!order.front().empty(),"missing opening order");
    b.activeStack=order.front().front()->unitId();
    check(b.activeStack==0||b.activeStack==1,"reserve acted first");
    int acts=0,firstAttack=0;
    bool bite=false;
    while(a->alive()&&d->alive()&&b.getRound()<=4){
        check(++acts<=40,"four-round exchange stalled");
        auto *actor=b.battleActiveUnit();
        check(actor&&!actor->isGhost(),"captive active");
        if(actor->unitId()>1||d->isGhost()) {
            check(s.play(BattleAction::makeDefend(actor)),"reserves or captive");
            continue;
        }
        auto *target=actor==a?d:a;
        const int hp=target->getAvailableHealth(),round=b.getRound();
        auto start=actor->getPosition();
        auto spot=target->getPosition();
        bool fired=false;
        if(actor==d && actor->isShooter()&&actor->canShoot()){
            auto shot=BattleAction::makeRangedAttack(actor,target);
            if(s.validate(shot)){
                check(s.play(shot),"ranged order");
                fired=true;
            }
        }
        if(!fired){
            auto rank=[&](const Hex &h){
                return std::make_tuple(int(Hex::getDistance(h,spot)),std::abs(h.getY()-5),int(Hex::getDistance(start,h)),h.toInt());
            };
            auto place=start;
            for(auto h:b.battleGetAvailableHexes(actor,true))if(rank(h)<rank(place))place=h;
            // All real attackers face one another down the middle lane.
            check(place.getY()==5,"unexpected flank");
            if(Hex::getDistance(place,spot)>1){
                check(start!=place,"no legal progress");
                auto move=BattleAction::makeMove(actor,place);
                check(s.validate(move)&&s.play(move),"move");
                continue;
            }
            auto attack=BattleAction::makeMeleeAttack(actor,spot,place);
            check(s.validate(attack)&&s.play(attack),"melee order");
        }
        if(actor==a){
            if(!firstAttack)firstAttack=round;
            ++result.strikes;
            if(d->isGhost()&&d->alive()){
                check(canBite&&!d->doubleWide()&&d->getAvailableHealth()==hp,"illegal or damaging bite");
                bite=true;
            }
        }else ++result.response;
    }
    result.reach+=firstAttack>0;
    result.first+=firstAttack==1;
    result.third+=firstAttack>=3;
    result.lost+=!a->alive();
    result.stopped+=!d->alive();
    result.health+=a->getAvailableHealth();
    result.opposingHealth+=d->getAvailableHealth();
    result.remaining+=a->getCount();
    result.opponent+=d->getCount();
    result.caught+=bite;
    result.bites+=s.server.bites.size();
    check(bite==!s.server.bites.empty(),"missing bite record");
    for(int id:{2,3})check(b.getStack(id)->getCount()==1&&b.getStack(id)->getFirstHPleft()==b.getStack(id)->getMaxHealth(),"reserve damage");
    if(d->isGhost()&&d->alive()){
        // Complete the release, without counting additional attacks or turns.
        ++result.stagger;
        int health=d->getAvailableHealth();
        auto old=d->unitId();
        while(d->isGhost()){
            check(++acts<=54,"late release");
            check(s.play(BattleAction::makeDefend(b.battleActiveUnit())),"late defend");
        }
        check(b.battleGetUnitByID(old)==d&&d->getAvailableHealth()==health,"identity after fourth round");
    }
}
static void checkAll(int count, bool product){
    std::vector<std::pair<std::string,std::string>> models={
        {baseKey,product?"Devourer":"Dreadnought"},
        {upKey,product?"Copperjaw":"Juggernaut"}};
    if(!product){
        models.push_back({"core:boneDragon","BoneDragon"});
        models.push_back({"core:ghostDragon","GhostDragon"});
        models.push_back({"hota.factory:hotaCouatl","Couatl"});
        models.push_back({"hota.factory:crimsonCouatl","CrimsonCouatl"});
    }
    for(const auto &m:models){
        for(bool ranged:{true,false}){
            auto foe=ranged?"core:zealot":"core:champion";
            Totals w;
            auto label=m.second+" "+(ranged?"Zealot":"Champion");
            std::cout<<"START exchange "<<label<<std::endl;
            for(int i=0;i<count;++i){
                auto team=i%2?DF:AT;
                Scenario sample(false,foe,false,team,ranged?22:8,"",4,1,m.first);
                check(sample.other->doubleWide()!=ranged,"target width");
                run(sample,product,team,4711507+i*379,w);
            }
            std::cout<<"EXCHANGE "<<label<<" n="<<w.n<<" hp="<<w.ownTotal<<" enemy="<<w.opposingTotal
                <<" touched="<<w.reach<<" r1="<<w.first<<" r3plus="<<w.third
                <<" actions="<<w.strikes<<" responses="<<w.response<<" defeated="<<w.lost
                <<" eliminated="<<w.stopped<<" caught="<<w.caught<<" held="<<w.stagger<<" bites="<<w.bites
                <<" ownhp="<<w.health<<" enemyhp="<<w.opposingHealth<<" owncount="<<w.remaining<<" enemycount="<<w.opponent<<std::endl;
            done("Four rounds "+label);
        }
    }
}
}
