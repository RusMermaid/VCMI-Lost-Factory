// SPDX-License-Identifier: GPL-2.0-or-later
// Based on the private RusMermaid VCMI checker kit. Linked separately, never loaded by the game.
#pragma once
#include "StdInc.h"
#include "lib/GameLibrary.h"
#include "lib/VCMIDirs.h"
#include "lib/filesystem/Filesystem.h"
#include "lib/logging/CBasicLogConfigurator.h"
#include "lib/CCreatureHandler.h"
#include "lib/spells/CSpellHandler.h"
#include "lib/battle/BattleInfo.h"
#include "lib/CStack.h"
#include "client/render/CDefFile.h"
#include "client/render/IImageLoader.h"
#include "server/CGameHandler.h"
#include "server/IGameServer.h"
#include "server/battles/BattleActionProcessor.h"
#include <SDL_pixels.h>
#include <iostream>
#if VCMI_VERSION_MINOR >= 8
#define ACTIONS
#include "lib/modding/ModManager.h"
#include "lib/modding/ModSnapshot.h"
#include "lib/battle/actions/BattleActionType.h"
#include "lib/spells/Problem.h"
#endif
// These client objects expect their host executable to supply the fatal
// error callback. A standalone test must exit with failure on every call.
void handleFatalError(const std::string &message, bool)
{
    throw std::runtime_error("VCMI client fatal error: " + message);
}
#include "lib/gameState/CGameState.h"
#include "lib/mapObjects/CGCreature.h"
#include "lib/mapObjects/CGTownInstance.h"
#include "lib/mapObjects/army/CStackBasicDescriptor.h"
#include "lib/battle/BattleAction.h"
#include "lib/battle/CObstacleInstance.h"
#include "lib/networkPacks/PacksForClient.h"
#include "lib/networkPacks/PacksForClientBattle.h"
#include "server/battles/BattleProcessor.h"

static constexpr auto AT = BattleSide::ATTACKER, DF = BattleSide::DEFENDER;
using Hex = BattleHex;
static void check(bool ok, const std::string &what)
{
    if (!ok)
        throw std::logic_error(what);
}

struct BattleWorld final : CGameState
{
    std::array<std::unique_ptr<CGCreature>, 2> armies;
    std::unique_ptr<CGTownInstance> stronghold;
    const CGTownInstance *getTown(ObjectInstanceID key) const override
    {
        return stronghold && key==stronghold->id ? stronghold.get() : nullptr;
    }
    BattleWorld()
    {
        preInit(LIBRARY);
        for (int i = 0; i != 2; i++)
        {
            auto a = std::make_unique<CGCreature>(this);
            a->id = ObjectInstanceID(i);
            a->tempOwner = PlayerColor(i);
            armies[i] = std::move(a);
        }
    }
    ~BattleWorld() override { currentBattles.clear(); }
    const CGObjectInstance *getObjInstance(ObjectInstanceID id) const override
    {
        return id.hasValue() && id.getNum() < 2 ? armies.at(id.getNum()).get() : nullptr;
    }
    const IGameSettings &getSettings() const override { return *LIBRARY->engineSettings(); }
};

#include "lib/battle/BattleUnitTurnReason.h"
#include "lib/battle/actions/ActionOption.h"
#include "lib/battle/UnitTurnStatus.h"
#include "lib/spells/AbilityCaster.h"
#include "lib/spells/ISpellMechanics.h"
#include "lib/spells/CSpell.h"
#include <cstdlib>
#include <iomanip>
#include <set>
static int passed=0;
static void done(const std::string &message) { ++passed; std::cout<<"PASS "<<message<<std::endl; }
static const std::string baseKey="hota.factory:hotaDreadnought", upKey="hota.factory:hotaJuggernaut";
static const CCreature *creature(const std::string &key){
    for(int i=0;i<int(LIBRARY->creh->size());i++){
        auto c=(*LIBRARY->creh)[i];if(c && c->getJsonKey()==key)return c;
    }
    throw std::runtime_error("unresolved "+key);
}
static std::string signature(const battle::Unit *u){
    if(!u)return "none";
    std::ostringstream s;
    s<<u->unitId()<<"/"<<u->unitType()->getJsonKey()<<" side="<<int(u->unitSide())<<" slot="<<u->unitSlot().getNum()
     <<" hex="<<u->getPosition().toInt()<<" units="<<u->getCount()<<" top="<<u->getFirstHPleft()
     <<" hp="<<u->getAvailableHealth()<<" ghost="<<u->isGhost()<<" valid="<<u->isValidTarget(false);
    return s.str();
}
struct LocalServer final:IGameServer{
    std::shared_ptr<BattleWorld> world=std::make_shared<BattleWorld>();
    std::shared_ptr<CGameState> match;
    int strikes=0,rounds=0;
    std::vector<std::pair<std::string,int>> effects;
    std::vector<int> bites;
    std::vector<std::string> lines;
    bool trace=true;
    void setState(EServerState) override{}
    EServerState getState() const override{return EServerState::GAMEPLAY;}
    bool isPlayerHost(const PlayerColor &) const override{return true;}
    bool hasPlayerAt(PlayerColor,GameConnectionID) const override{return true;}
    bool hasBothPlayersAtSameConnection(PlayerColor,PlayerColor) const override{return true;}
    bool canSaveGame() const override{return false;}
    void sendPack(CPackForClient &,GameConnectionID) override{}
    void applyPack(CPackForClient &p) override{
        if(dynamic_cast<BattleNextRound*>(&p)){++rounds;if(trace)std::cout<<"ROUND "<<rounds<<std::endl;}
        if(dynamic_cast<BattleAttack*>(&p)){++strikes;if(trace)std::cout<<"STRIKE\n";}
        if(auto *fx=dynamic_cast<BattleAnimationPlayed*>(&p)){
            for(auto &d:fx->targets){
                if(trace)std::cout<<"EFFECT "<<fx->animation.getName()<<" hex="<<d.tile.toInt()<<" target="<<d.unitID<<" audio="<<fx->sound.getName()<<std::endl;
                effects.emplace_back(fx->animation.getName(), d.tile.toInt());
            }
        }
        if(auto *sc=dynamic_cast<BattleSpellCast*>(&p)){
            if(sc->spellID.toSpell()->getJsonKey()=="lostfactory:devouringBite"){
                check(sc->activeCast,"no active body animation");
                bites.push_back(sc->tile.toInt());
                if(trace)std::cout<<"JAW "<<sc->casterStack<<" destination="<<sc->tile.toInt()<<" affected="<<sc->affectedCres.size()<<std::endl;
            }
            if(trace)std::cout<<"CAST "<<sc->spellID.toSpell()->getJsonKey()<<" active="<<sc->activeCast<<std::endl;
        }
        if(auto *log=dynamic_cast<BattleLogMessage*>(&p)){
            for(const auto &line:log->lines){
                lines.push_back(line.toString(LIBRARY->staticTexts()));
                if(trace)std::cout<<"LOG "<<lines.back()<<std::endl;
            }
        }
        if(auto *turn=dynamic_cast<BattleSetActiveStack*>(&p))
            if(trace)std::cout<<"ACTIVATE "<<turn->stack<<" reason="<<int(turn->reason)<<std::endl;
        if(match)match->apply(p);else world->apply(p);
        if(trace && !match && dynamic_cast<BattleUnitsChanged*>(&p) && !world->currentBattles.empty()){
            auto&b=*world->currentBattles.front();
            for(auto &u:b.stacks)std::cout<<"UPDATE "<<signature(u.get())<<std::endl;
        }
    }
};
struct Scenario{
    LocalServer server;
    CGameHandler game{server,server.world};
    BattleActionProcessor processor{game.battles.get(),&game};
    BattleInfo &battle;
    CStack *actor,*other;
    Scenario(bool up=true,const std::string &enemy="core:monk",bool extra=false,BattleSide side=AT,int count=37,
            const std::string &ally="",int actorCount=5,int gap=1,const std::string &actorKey="")
        :battle(*game.gs->currentBattles.emplace_back(std::make_unique<BattleInfo>(game.gs.get()))){
        for(auto s:{AT,DF}){
            int i=s==AT?0:1;
            battle.getSide(s).color=PlayerColor(i);battle.getSide(s).armyObjectID=ObjectInstanceID(i);
        }
        battle.terrainType=TerrainId(0);battle.battlefieldType=BattleField(0);battle.activeStack=0;
        int d=side==AT?1:-1;
        const auto them=side==AT?DF:AT;
        battle.generateNewStack(0,CStackBasicDescriptor(creature(actorKey.empty()?(up?upKey:baseKey):actorKey),actorCount),side,SlotID(4),Hex(8-d,5));
        battle.generateNewStack(1,CStackBasicDescriptor(creature(enemy),count),them,SlotID(2),Hex(8-d+d*gap,5));
        if(!ally.empty())battle.generateNewStack(2,CStackBasicDescriptor(creature(ally),1),side,SlotID(1),Hex(8-d,4));
        if(extra)battle.generateNewStack(3,CStackBasicDescriptor(creature("core:pikeman"),67),them,SlotID(3),Hex(8+d,7));
        battle.localInit();
        while(battle.getRound()<1)battle.nextRound();
        actor=battle.getStack(0);other=battle.getStack(1);
    }
    bool issue(const BattleAction &order){
        return processor.makePlayerBattleAction(battle,battle.battleGetOwner(battle.battleActiveUnit()),order);
    }
    bool play(const BattleAction &order){
        return game.battles->makePlayerBattleAction(battle.battleID,battle.battleGetOwner(battle.battleActiveUnit()),order);
    }
    bool validate(const BattleAction&order){
        spells::detail::ProblemImpl p;
        return BattleActionType::find(order)->validate(*server.world,battle,order,p);
    }
    void bless(CStack *u,int duration=5){
        auto spell=SpellID(41).toSpell();
        check(spell->getJsonKey()=="core:bless","Bless lookup");
        spells::AbilityCaster proxy(u,0);spells::BattleCast cast(&battle,&proxy,spells::Mode::PASSIVE,spell);
        cast.setSpellLevel(0);cast.setEffectDuration(duration);
        spells::Target target{spells::Destination(u)};
        check(spell->battleMechanics(&cast)->canBeCastAt(target),"Bless blocked");
        cast.cast(game.spellcastEnvironment(),target);
    }
    void prepare(int wound=7){
        int64_t hp=wound;other->damage(hp);
        if(other->shots.available()>0)other->shots.use(1);
        if(other->casts.available()>0)other->casts.use(1);
        bless(other);
        std::cout<<"BEFORE "<<signature(other)<<" shots="<<other->shots.available()<<" casts="<<other->casts.available()<<std::endl;
    }
    BattleAction bite()const{return BattleAction::makeMeleeAttack(actor,other->getPosition(),actor->getPosition());}
    void report(){
        auto *same=battle.battleGetUnitByID(1);
        check(same==other,"unit pointer changed");
        std::cout<<"AFTER "<<signature(same)<<" shots="<<other->shots.available()<<" casts="<<other->casts.available()
         <<" reach="<<actor->getMovementRange()<<" end="<<battle.battleIsFinished().has_value()
         <<" active="<<battle.activeStack<<" round="<<battle.getRound()<<std::endl;
    }
};
struct View final:CBattleInfoCallback{
    const BattleInfo& current;
    PlayerColor viewer;
    View(const BattleInfo&b,BattleSide side):current(b),viewer(b.sideToPlayer(side)){}
    const IBattleInfo* getBattle()const override{return &current;}
    std::optional<PlayerColor> getPlayerID()const override{return viewer;}
};
