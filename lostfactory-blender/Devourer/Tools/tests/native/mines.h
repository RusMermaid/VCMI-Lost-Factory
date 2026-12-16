// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
// Uses the stock game library, scripted effect and production movement handler.
// A spell normally scatters several random patches. Isolate one of the newly
// created patches and place it on the chosen test hex before issuing the order.
static SpellID mineSpell(const std::string &key){
    const auto *value=LIBRARY->spells()->getByName(key);
    check(value,"missing spell "+key);
    return value->getId();
}
static std::shared_ptr<SpellCreatedObstacle> fieldPatch(Scenario &s,Hex where,bool sand){
    check(s.battle.obstacles.empty(),"dirty field");
    check(spell(s,s.other,sand?10:11,{spells::Destination()},true),"unable to cast obstacle spell");
    check(s.battle.obstacles.size()==4,"expected four patches, got "+std::to_string(s.battle.obstacles.size()));
    auto p=std::dynamic_pointer_cast<SpellCreatedObstacle>(s.battle.obstacles.front());
    check(p&&p->hidden&&!p->revealed&&p->passable&&p->trap==sand&&p->casterSide==s.other->unitSide(),"obstacle properties");
    check(sand||p->getTrigger()==mineSpell("core:landMineTrigger"),"wrong obstacle trigger");
    s.battle.obstacles.resize(1);
    p->pos=where;
    p->customSize=BattleHexArray{where};
    check(!p->visibleForSide(s.actor->unitSide(),false),"already visible");
    return p;
}
static void crossing(bool up,bool back,BattleSide side, bool control=false){
    Scenario s(up,"core:monk",false,side,37,"",5,6,control?"core:behemoth":"");
    const int d=side==AT?1:-1,x=8-d;
    auto *u=s.actor;
    Hex mark(x+(back?-2:1)*d,5),dest(x+(back?-3:3)*d,5);
    auto p=fieldPatch(s,mark,false);
    auto before=u->getAvailableHealth();
    auto ability=mineSpell("core:landMineTrigger");
    check(u->hasImmunity(ability)==!control && u->hasAbsoluteImmunity(ability)==!control,"immunity bonus");
    auto command=BattleAction::makeMove(u,dest);
    check(s.validate(command)&&s.issue(command),"invalid move through field");
    auto damage=before-u->getAvailableHealth();
    std::cout<<"CROSS "<<signature(u)<<" start="<<x<<" mark="<<mark.toInt()<<" path="<<(back?"rear":"fore")<<" damage="<<damage<<" patches="<<s.battle.obstacles.size()<<" revealed="<<p->revealed<<std::endl;
    check(u->getPosition()==dest,"unexpected stop");
    if(control){
        check(damage>0&&s.battle.obstacles.empty(),"control failed to set off and consume the mine");
        return;
    }
    check(damage==0&&s.battle.obstacles.size()==1&&s.battle.obstacles[0]==p&&!p->revealed,"mine triggered or revealed");
    // A normal friendly stack walks onto precisely the mine just crossed.
    s.battle.generateNewStack(2,CStackBasicDescriptor(creature("core:pikeman"),50),side,SlotID(0),Hex(mark.getX(),4));
    s.battle.stacks.back()->localInit(&s.battle);
    s.battle.nextTurn(2,BattleUnitTurnReason::TURN_QUEUE);
    auto *ordinary=s.battle.getStack(2);
    auto initial=ordinary->getAvailableHealth();
    auto step=BattleAction::makeMove(ordinary,mark);
    check(s.validate(step)&&s.issue(step),"second walker blocked");
    std::cout<<"SECOND "<<signature(ordinary)<<" damage="<<initial-ordinary->getAvailableHealth()<<" patches="<<s.battle.obstacles.size()<<std::endl;
    check(ordinary->getAvailableHealth()<initial&&s.battle.obstacles.empty(),"mine no longer live after immune crossing");
}
static void moatTrial(bool up,bool tower,bool control=false){
    Scenario s(up,"core:monk",false,AT,37,"",5,6,control?"core:behemoth":"");
    auto &town=s.server.world->stronghold;
    town=std::make_unique<CGTownInstance>(s.game.gs.get());
    town->id=ObjectInstanceID(2);town->ID=Obj::TOWN;
    town->subID=MapObjectSubID(tower?2:creature(baseKey)->getFactionID().getNum());
    town->tempOwner=PlayerColor(1);
    town->addBuilding(BuildingID::FORT);town->addBuilding(BuildingID::CITADEL);
    s.battle.townID=town->id;
    check(s.battle.hasMoat(),"missing Citadel");
    s.battle.moveUnit(0,Hex(7,3));
    auto *u=s.actor;
    // Use the unmodified moat effect so the Tower and Factory tests
    // inherit their distinct trigger abilities, geometry and minimum damage.
    int id=mineSpell(tower?"core:towerMoat":"hota.factory:factoryMoat").getNum();
    check(spell(s,s.other,id,{spells::Destination()},true),"moat placement");
    auto saved=s.battle.obstacles.size();
    auto before=u->getAvailableHealth();
    auto go=BattleAction::makeMove(u,Hex(10,3));
    check(s.validate(go)&&s.issue(go),"entrance to moat");
    std::cout<<"MOAT "<<(tower?"tower":"factory")<<" "<<signature(u)<<" damage="<<before-u->getAvailableHealth()<<" patches="<<saved<<"->"<<s.battle.obstacles.size()<<std::endl;
    check(saved>0,"empty moat");
    if(tower&&!control)check(before==u->getAvailableHealth()&&s.battle.obstacles.size()==saved,"tower mine triggered");
    else check(before>u->getAvailableHealth(),"unexpected immunity to test moat");
}
static void controls(bool up){
    Scenario s(up,"core:monk",false,AT,37,"",5,6);
    auto *u=s.actor;
    auto initial=u->getAvailableHealth();
    check(spell(s,s.other,21,{spells::Destination(u->getPosition())},true),"Fireball blocked");
    check(u->getAvailableHealth()<initial,"Fireball did not damage unit");
    auto p=fieldPatch(s,Hex(8,5),true);
    auto dash=BattleAction::makeMove(u,Hex(10,5));
    check(s.validate(dash)&&s.issue(dash),"Quicksand order");
    std::cout<<"OTHER "<<signature(u)<<" Fireball="<<initial-u->getAvailableHealth()<<" Quicksand revealed="<<p->revealed<<std::endl;
    check(u->getPosition()==Hex(8,5)&&p->revealed,"Quicksand protection spilled over");
}
static void mineSuite(){
    measure("ordinary",[]{crossing(false,false,AT,true);done("Land Mine affects a two-hex control");});
    measure("ordinary moat",[]{moatTrial(false,true,true);done("Tower affects a two-hex control");});
    for(bool up:{false,true}){
        std::string who=up?"Copperjaw":"Devourer";
        for(auto side:{AT,DF})for(bool rear:{false,true}){
            auto test=who+(side==AT?" L":" R")+(rear?" rear":" front");
            measure(test,[&]{crossing(up,rear,side);done(test+" crosses mine intact, following Pikemen take damage");});
        }
        measure(who+" moat",[&]{moatTrial(up,true);done(who+" crosses the Tower minefield");});
        measure(who+" barbs",[&]{moatTrial(up,false);done(who+" takes Barbs damage");});
        measure(who+" controls",[&]{controls(up);done(who+" is still affected by Fireball and Quicksand");});
    }
}
static void configuredRates(){
    constexpr int total=750;
    for(bool up:{false,true}){
        int hits=0,expected=0;
        const int rate=up?30:20;
        for(int i=0;i<total;++i){
            BattleSide side=i%2==0?AT:DF;
            Scenario s(up,"core:monk",false,side,1+(i%3)*3000,"",1);
            int seed=150013+487*i;
            s.game.randomizer->setSeed(seed);
            GameRandomizer oracle(*s.game.gs);
            oracle.setSeed(seed);
            bool success=oracle.rollCombatAbility(ObjectInstanceID(side==AT?0:1),rate);
            expected+=success;
            s.server.trace=false;
            auto hp=s.other->getAvailableHealth();
            check(s.issue(s.bite()),"chance attack");
            if(s.other->isGhost()){
                ++hits;check(hp==s.other->getAvailableHealth()&&s.server.strikes==0,"capture damage");
            }else check(s.server.strikes>0&&hp>s.other->getAvailableHealth(),"miss did not strike");
            check(success==s.other->isGhost(),"RNG disagreement at seed "+std::to_string(seed)+" rate="+std::to_string(rate));
        }
        std::cout<<"RATE "<<(up?"Copperjaw":"Devourer")<<" percent="<<rate<<" seeds="<<total<<" expected="<<expected<<" actual="<<hits<<std::endl;
        check(hits==expected&&hits>0&&hits<total,"bad probability");
        done(std::string(up?"Copperjaw":"Devourer")+" actual melee results exactly match seeded engine rolls");
    }
}
