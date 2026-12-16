// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
// Controlled positioning trial. Six machines, split various ways, get one
// series of legal primary orders against ten adjacent Titans who defend.
// No movement cost, hero, AI or other targets. On the first capture, stop
// attacking and defend until the original stack is physically back.
struct FormationTrial
{
    int success=0, attempts=0, losses=0, titanHP=0, first=0, heldHP=0;
};
static void playFormation(bool up, int lines, int seed, BattleSide side, FormationTrial &result)
{
    Scenario s(up,"core:titan",false,side,10,"",6/lines);
    s.game.randomizer->setSeed(seed);
    s.server.trace=false;
    int d=side==AT ? 1 : -1;
    const Hex center=s.other->getPosition();
    std::vector<Hex> noses, far;
    for (int y=4; y<=6; ++y) {
        std::vector<int> adjacent;
        for (auto p:center.getNeighbouringTiles())
            if (p.getY()==y) adjacent.push_back(p.getX());
        check(adjacent.size()==2, "invalid perimeter");
        std::sort(adjacent.begin(),adjacent.end());
        const int nearX=adjacent[side==AT ? 0 : 1], farX=adjacent[side==AT ? 1 : 0];
        if (y!=5) noses.emplace_back(nearX,y);
        far.emplace_back(farX+d,y);
    }
    noses.insert(noses.end(),far.begin(),far.end());
    std::vector<int> machineIDs{0};
    const int slots[]={0,1,2,3,5};
    for (int i=1; i<lines; ++i) {
        s.battle.generateNewStack(i+1,CStackBasicDescriptor(creature(up?upKey:baseKey),6/lines),side,SlotID(slots[i-1]),noses.at(i-1));
        s.battle.getStack(i+1)->localInit(&s.battle);
        machineIDs.push_back(i+1);
    }
    std::set<int> occupied{center.toInt()};
    for (int id:machineIDs) {
        auto *who=s.battle.getStack(id);
        check(occupied.insert(who->getPosition().toInt()).second, "front collision");
        check(occupied.insert(who->occupiedHex().toInt()).second, "back collision");
    }
    // Simulate the faster defender using the normal defend action first.
    s.battle.activeStack=1;
    check(s.play(BattleAction::makeDefend(s.other)), "Titan defend");
    const int healthy=s.other->getAvailableHealth();
    check(healthy==3000 && s.battle.getRound()==1, "opening contact");
    int roll=0, holder=-1;
    std::set<int> used;
    while (s.battle.getRound()==1 && !s.other->isGhost()) {
        auto *m=s.battle.battleActiveUnit();
        check(m && m->unitSide()==side && used.insert(m->unitId()).second, "invalid attack queue");
        const int before=s.other->getAvailableHealth();
        auto attack=BattleAction::makeMeleeAttack(m,center,m->getPosition());
        check(s.validate(attack), "illegal position");
        const int actorID=m->unitId();
        check(s.play(attack), "rejected command");
        ++roll;
        check(roll<=lines, "extra roll");
        if (s.other->isGhost()) {
            holder=actorID;
            check(s.other->getAvailableHealth()==before && s.server.bites.size()==1, "damaging capture");
            ++result.success;
            if (roll==1) ++result.first;
            result.heldHP+=before;
        } else {
            check(s.other->getAvailableHealth()<before && s.server.bites.empty(), "miss did not strike");
        }
    }
    result.attempts+=roll;
    check(holder>=0 || roll==lines, "missing primary attack");
    const int remaining=s.other->getAvailableHealth();
    result.titanHP+=healthy-remaining;
    int alive=0;
    for (int id:machineIDs) {
        auto *u=s.battle.battleGetUnitByID(id);
        if (u && u->alive()) alive+=u->getCount();
    }
    result.losses+=6-alive;
    if (holder>=0) {
        advanceOthers(s,holder,3);
        check(!s.other->isGhost() && s.battle.battleGetUnitByID(1)==s.other &&
              s.other->getPosition()==center && s.other->getAvailableHealth()==remaining,
              "could not account for earlier damage");
        // Defend grants +20 percent until the defender's own next turn.
        // It has received no activation yet, even across the round changes.
        const auto def=s.other->getDefense(false);
        check(s.other->getAttack(false)==12 && def==14 && s.other->hasBonusOfType(BonusType::UNIT_DEFENDING),
              "defending return "+std::to_string(s.other->getAttack(false))+"/"+std::to_string(def));
        for (int k=0; k<19 && s.battle.activeStack!=1; ++k) {
            auto *current=s.battle.battleActiveUnit();
            check(current && s.play(BattleAction::makeDefend(current)), "could not complete return round");
        }
        check(s.battle.activeStack==1 && s.other->getAttack(false)==12 && s.other->getDefense(false)==12 &&
              !s.other->hasBonusOfType(BonusType::UNIT_DEFENDING), "unmodified defense bonus on next Titan activation");
    }
}
static void formation(int count)
{
    check(count>0 && count<=2000,"trial length");
    for (bool up:{false,true}) {
        int first=-1, prior=-1;
        for (int n:{1,2,3,6}) {
            std::string who=std::string(up?"Copperjaw":"Devourer")+" split "+std::to_string(n);
            measure(who,[&]{
                FormationTrial result;
                for (int k=0; k<count; ++k) {
                    if (k%100==0) std::cout<<"FORMATIONS "<<who<<" "<<k<<std::endl;
                    playFormation(up,n,150013+k*487,(k%2)?DF:AT,result);
                }
                std::cout<<"FORMATION "<<who<<" n="<<count<<" first="<<result.first<<" captured="<<result.success
                         <<" attacks="<<result.attempts<<" losses="<<result.losses<<" damage="<<result.titanHP
                         <<" held="<<result.heldHP<<std::endl;
                if (first<0) first=result.first;
                check(result.first==first && result.success>=prior && result.attempts<=n*count, "prefix comparison");
                prior=result.success;
                done(who+" command series, damage accounting and same-ID releases");
            });
        }
    }
}
