// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
// Use stock creature and spell actions to test independent pieces of state
// that coexist with a captive and must still belong to the right stack.
static void preBound(bool up,BattleSide side,bool leaves){
    Scenario s(up,"core:monk",false,side,37);
    s.server.trace=false;
    auto& b=s.battle;
    auto home=s.actor->getPosition();
    int x=home.getX();
    Hex treePos(x,4);
    b.generateNewStack(2,CStackBasicDescriptor(creature("core:dendroidGuard"),18),
                     side==AT?DF:AT,SlotID(3),treePos);
    auto *tree=b.getStack(2);
    tree->localInit(&b);
    // A slower Dwarf keeps the turn open after the tree moves, so this
    // check observes the state before the machine starts round three.
    b.generateNewStack(3,CStackBasicDescriptor(creature("core:dwarf"),1),side,SlotID(5),Hex(3,9));
    b.getStack(3)->localInit(&b);
    b.activeStack=2;
    auto hit=BattleAction::makeMeleeAttack(tree,home,treePos);
    check(s.validate(hit)&&s.play(hit),"dendroid opening");
    check(tree->alive()&&s.actor->alive()&&s.actor->getMovementRange()==0,"real prior Bind missing");
    advanceOthers(s,0,1);
    int hp=s.other->getAvailableHealth();
    check(s.validate(s.bite())&&s.play(s.bite())&&s.other->isGhost(),"bound bite");
    advanceOthers(s,0,2);
    check(s.other->isGhost()&&s.actor->getMovementRange()==0,"old Bind broke capture");
    advanceOthers(s,2,2);
    if(leaves){
        auto move=BattleAction::makeMove(tree,Hex(x,2));
        check(s.validate(move)&&s.play(move)&&tree->getPosition()==Hex(x,2),"dendroid could not leave");
        check(b.getRound()==2&&b.activeStack==3,"tree did not leave before reserve");
        check(s.other->isGhost()&&s.other->alive(),"dendroid departure exposed captive");
    }
    advanceOthers(s,0,3);
    check(!s.other->isGhost()&&s.other->getAvailableHealth()==hp&&s.actor->getPosition()==home,"prior Bind broke release");
    std::cout<<"TREE leaves="<<leaves<<" reach="<<s.actor->getMovementRange()<<" remain="
             <<s.actor->getBonusesOfType(BonusType::BIND_EFFECT)->size()<<std::endl;
    check((s.actor->getMovementRange()>0)==leaves,"independent Bind was retained or stripped incorrectly");
}

static void linkedOriginal(bool up,BattleSide side,int expiry){
    Scenario s(up,"core:monk",false,side,37,"core:titan");
    s.server.trace=false;
    s.battle.moveUnit(2,Hex(side==AT?2:14,2));
    const int hp=s.other->getAvailableHealth()-7;
    s.prepare();
    auto origin=s.other->getPosition();
    auto *u=s.other;
    auto *magic=SpellID(65).toSpell();
    check(magic->getJsonKey()=="core:clone","Clone lookup");
    spells::AbilityCaster proxy(u,0);
    spells::BattleCast cast(&s.battle,&proxy,spells::Mode::PASSIVE,magic);
    cast.setSpellLevel(0);cast.setEffectPower(1);cast.setEffectDuration(expiry==2?1:5);
    spells::Target t{spells::Destination(u)};
    check(magic->battleMechanics(&cast)->canBeCastAt(t),"cannot clone control");
    cast.cast(s.game.spellcastEnvironment(),t);
    check(u->hasClone()&&!u->isClone(),"missing clone");
    int id=u->cloneID;
    auto*mirror=s.battle.getStack(id);
    check(mirror&&mirror->isClone()&&mirror->getCount()==37&&mirror->alive(),"bad clone state");
    check(s.validate(s.bite())&&s.play(s.bite()),"try capture original with clone");
    check(u->isGhost()&&u->alive()&&u->hasClone()&&u->cloneID==id,"missing original or link");
    check(mirror->alive()&&!mirror->isGhost(),"clone should be active");
    if(expiry==1){
        advanceOthers(s,2,1);
        auto shot=BattleAction::makeRangedAttack(s.battle.getStack(2),mirror);
        check(s.validate(shot)&&s.play(shot),"cannot hit independent clone");
        check(!mirror->alive()&&!u->hasClone()&&u->isGhost(),"clone death should clear only clone link");
    }
    advanceOthers(s,0,2);
    check(u->isGhost()&&s.actor->getMovementRange()>0,"link broke timer or movement");
    advanceOthers(s,0,3);
    check(s.battle.battleGetUnitByID(1)==u&&u->isValidTarget(false)&&!u->isGhost()&&u->getPosition()==origin,"original not restored");
    check(u->shots.available()==11&&u->getAvailableHealth()==hp&&u->getAttack(false)==6,"restored wrong unit");
    std::cout<<"LINK expiry="<<expiry<<" linked="<<u->hasClone()<<" HP="<<u->getAvailableHealth()<<std::endl;
    if(!expiry)check(u->cloneID==id&&mirror->alive()&&!mirror->isGhost()&&mirror->getAttack(false)==12,"remaining clone altered");
    else check(!u->hasClone()&&(mirror->isGhost()||!mirror->alive()),"expired copy still linked");
}

static void concurrent(){
    for(bool up:{false,true})for(auto side:{AT,DF}){
        std::string id=std::string(up?"Copperjaw ":"Devourer ")+(side==AT?"left ":"right ");
        for(bool leaves:{true,false})measure(id+"prior binding",[&]{
            preBound(up,side,leaves);
            done(id+(leaves?"restores movement after the binding tree leaves":"retains a separate active Bind"));
        });
        for(int kind=0;kind<3;kind++)measure(id+"linked original "+std::to_string(kind),[&]{
            linkedOriginal(up,side,kind);
            done(id+std::vector<std::string>{"original with surviving Clone","original after Clone destruction","original after Clone expiry"}[kind]);
        });
    }
}
