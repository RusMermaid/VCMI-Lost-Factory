// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
// Real battle actions that exercise both extremes of the whole-stack rule,
// collateral shots, and the creature-only battle modifier after ordinary death.
namespace continuity {
static std::string title(bool up,BattleSide side) {
    return std::string(up?"Copperjaw":"Devourer")+(side==AT?" L ":" R ");
}
static void countTest(bool up,BattleSide side,int n){
    Scenario s(up,"core:monk",false,side,n,"",1);
    s.server.trace=false;
    s.prepare(29);
    auto &b=s.battle;
    auto *u=s.other;
    const auto id=u->unitId();
    const auto home=u->getPosition();
    const auto owner=u->unitSide();
    const auto slot=u->unitSlot();
    const int64_t expected=(int64_t(n)-1)*30+1;
    auto same=[&]{
        check(b.battleGetUnitByID(id)==u && u->unitSide()==owner && u->unitSlot()==slot,"owner or slot changed");
        check(u->getCount()==n && u->getFirstHPleft()==1 && u->getAvailableHealth()==expected,"front wound or count changed");
        check(u->shots.available()==11 && u->casts.available()==0,"resource drift");
    };
    same();
    check(s.actor->getCount()==1 && s.validate(s.bite()) && s.play(s.bite()),"lone captor attack");
    check(s.server.strikes==0 && s.server.bites.size()==1,"successful bite included a strike");
    missing(s); same();
    check(b.getRound()==2 && b.activeStack==0,"captive interrupted next activation");
    check(s.play(BattleAction::makeDefend(s.actor)),"hold defend");
    same();
    check(b.getRound()==3 && !u->isGhost() && u->getPosition()==home,"normal release");
    check(u->getAttack(false)==6 && u->getDefense(false)==4,"skill loss");
    done(title(up,side)+"one holder, "+std::to_string(n)+(n==1?" Monk":" Monks")+", one front HP, same slot and shots");
}
static void splash(bool up,BattleSide side,const std::string& shooter){
    Scenario s(up,"core:monk",true,side,37,shooter,2);
    s.server.trace=false;
    auto& b=s.battle;
    CStack *source=b.getStack(2), *aim=b.getStack(3);
    const auto home=s.other->getPosition();
    source->setPosition(Hex(side==AT?3:13,5));
    aim->setPosition(Hex(8,4));
    b.generateNewStack(4,CStackBasicDescriptor(creature("core:pikeman"),61),
            side==AT?DF:AT,SlotID(5),Hex(8,3));
    auto *bystander=b.getStack(4);
    bystander->localInit(&b);
    check(Hex::getDistance(aim->getPosition(),home)==1 &&
          Hex::getDistance(aim->getPosition(),bystander->getPosition())==1,"splash layout");
    s.prepare();
    auto hp=aim->getAvailableHealth(), exposed=bystander->getAvailableHealth();
    check(s.play(s.bite()),"splash setup bite");
    missing(s);
    advanceOthers(s,2,1);
    const int ammo=source->shots.available();
    auto shot=BattleAction::makeRangedAttack(source,aim);
    check(s.validate(shot)&&s.play(shot),"splash order");
    check(aim->getAvailableHealth()<hp && bystander->getAvailableHealth()<exposed
          && source->shots.available()==ammo-1,"both exposed stacks must take damage from one shot");
    missing(s);
    check(s.other->getAvailableHealth()==1103 && s.other->getCount()==37,"collateral reached ghost");
    advanceOthers(s,0,3);
    check(!s.other->isGhost() && b.battleGetUnitByID(1)==s.other && s.other->getPosition()==home &&
          s.other->getAvailableHealth()==1103 && s.other->shots.available()==11,"splash release");
    done(title(up,side)+shooter+" damaged the target and a neighbour, hidden neighbour stayed unharmed");
}
static void laterDeath(bool up,BattleSide side,int bites){
    Scenario s(up,"core:monk",true,side,37);
    s.server.trace=false;
    s.prepare();
    auto &b=s.battle;
    auto *u=s.other;
    auto *ally=b.getStack(3);
    auto home=u->getPosition();
    const int attack=bites==1?6:3, defense=bites==1?4:2;
    for(int i=0;i<bites;++i){
        check(s.play(s.bite()),"pre-resurrection capture");
        missing(s);
        advanceOthers(s,0,3+2*i);
        check(!u->isGhost()&&u->getAvailableHealth()==1103,"captive must return before lethal damage");
    }
    check(u->getAttack(false)==attack&&u->getDefense(false)==defense,"release stat loss");
    check(spell(s,s.actor,15,{spells::Destination(u)},true,1800),"lethal Magic Arrow after release");
    s.game.battles->flushPendingEvents(b);
    check(!u->alive()&&b.battleGetUnitByID(1)==u&&ally->alive(),"unrelated survivor missing");
    check(spell(s,ally,38,{spells::Destination(u)},true,180),"Resurrection of released living unit");
    s.game.battles->flushPendingEvents(b);
    check(b.battleGetUnitByID(1)==u&&u->alive()&&!u->isGhost()&&u->getPosition()==home,"Resurrection identity");
    std::cout<<"REBORN "<<title(up,side)<<"rank="<<bites<<" hp="<<u->getAvailableHealth()
             <<" attack="<<u->getAttack(false)<<" defense="<<u->getDefense(false)<<" shots="<<u->shots.available()<<std::endl;
    check(u->getAvailableHealth()==180 && u->getCount()==6 && u->shots.available()==11,"normal 180 HP revival and spent shot");
    check(u->getAttack(false)==attack && u->getDefense(false)==defense,"penalty after death and revival");
    done(title(up,side)+"Resurrection after release retained "+std::to_string(bites==1?50:75)+"% penalty");
}
static void checkAll(){
    for(bool up:{false,true})for(auto side:{AT,DF}){
        for(int count:{1,1000000})
            measure(title(up,side)+"one and many",[&]{countTest(up,side,count);});
        for(auto who:{"core:lich","core:magog"})
            measure(title(up,side)+who,[&]{splash(up,side,who);});
        for(int n:{1,2})
            measure(title(up,side)+"later death",[&]{laterDeath(up,side,n);});
    }
}
}
