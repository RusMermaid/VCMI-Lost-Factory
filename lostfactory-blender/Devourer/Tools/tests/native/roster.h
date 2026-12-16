// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
// Sweep the active registry. Derive eligibility from the loaded creature
// and its stack, independently of the overlay's identifiers. Each case
// runs in a fresh battle with the chance forced to 100 in a private copy.
struct RosterCount {
    int total = 0, captured = 0, wide = 0, nonliving = 0, protectedCount = 0;
    int shots = 0, casts = 0, wounded = 0;
    int maxHP = 0;
};
static void testRecruit(bool up, BattleSide side, const CCreature *entry, RosterCount &n)
{
    const auto name = entry->getJsonKey();
    Scenario s(up, name, false, side, 71, "", 3);
    s.server.trace = false;
    s.game.randomizer->setSeed(133001 + entry->getIndex());
    auto *u = s.other;
    auto before = u->getFirstHPleft();
    if (before > 1) {
        int64_t wound = std::min<int>(before - 1, 11);
        u->damage(wound);
    }
    bool useShot = u->shots.available() > 0;
    bool useCast = u->casts.available() > 0;
    if (useShot) u->shots.use(1);
    if (useCast) u->casts.use(1);
    auto hp = u->getFirstHPleft();
    auto count = u->getCount();
    auto total = u->getAvailableHealth();
    auto shots = u->shots.available();
    auto casts = u->casts.available();
    auto slot = u->unitSlot();
    auto owner = u->unitSide();
    auto cell = u->getPosition();
    auto atk = u->getAttack(false);
    auto def = u->getDefense(false);
    check(u->unitType() == entry && u->unitId() == 1 && count == 71, "roster fixture");
    check(u->isValidTarget(false) && s.validate(s.bite()), "unselectable primary target");
    if (entry->isDoubleWide() || u->isInvincible()) {
        // Use a normal melee action without advancing to a separate AI turn.
        check(s.issue(s.bite()), "primary melee rejected");
        check(s.server.bites.empty() && !u->isGhost() && s.server.strikes > 0, "ineligible swallowed");
        if (entry->isDoubleWide()) ++n.wide;
        else ++n.protectedCount; // Untargetable, regardless of faction
    } else {
        check(s.play(s.bite()), "eligible command rejected");
        missing(s);
        check(s.battle.getRound() == 2 && s.battle.activeStack == 0, "first activation");
        check(s.server.bites.size() == 1 && !s.server.strikes, "strike on capture");
        check(s.play(BattleAction::makeDefend(s.actor)), "defend under load");
        auto *back = s.battle.battleGetUnitByID(1);
        check(s.battle.getRound() == 3 && back == u && u->unitType() == entry, "turn or identity");
        check(u->unitSide() == owner && u->unitSlot() == slot && u->getPosition() == cell, "slot, side, hex");
        check(u->isValidTarget(false) && !u->isGhost(), "hidden after release");
        check(count == u->getCount() && hp == u->getFirstHPleft() && total == u->getAvailableHealth(), "wound or count");
        check(shots == u->shots.available() && casts == u->casts.available(), "spent resources");
        check(!s.actor->hasBonusOfType(BonusType::BIND_EFFECT), "binding after release");
        const auto expectedA = atk - entry->getBaseAttack() / 2;
        const auto expectedD = def - entry->getBaseDefense() / 2;
        const auto afterA = u->getAttack(false), afterD = u->getDefense(false);
        std::cout << "RESTORED " << name << " own=" << entry->getBaseAttack() << "/"
                  << entry->getBaseDefense() << " got=" << afterA << "/" << afterD
                  << " expect=" << expectedA << "/" << expectedD << " shots=" << shots
                  << " casts=" << casts << " top=" << hp << " hp=" << total << std::endl;
        check(expectedA == afterA && expectedD == afterD, "penalty after release");
        ++n.captured;
        if (!entry->isLiving()) ++n.nonliving;
        n.casts += useCast;
        n.shots += useShot;
        n.wounded += before != hp;
        n.maxHP = std::max<int>(n.maxHP, total);
    }
    ++n.total;
}
static void roster()
{
    for (bool up : {false, true}) for (auto side : {AT, DF}) {
        RosterCount n;
        std::string who = std::string(up ? "Copperjaw" : "Devourer") + (side == AT ? " L" : " R");
        int eligibleRows = 0;
        for (int k = 0; k < int(LIBRARY->creh->size()); ++k) {
            auto c = (*LIBRARY->creh)[k];
            if (!c || c->special || c->getLevel() < 1 || c->getLevel() > 7) continue;
            ++eligibleRows;
            measure(who + " " + c->getJsonKey(), [&]{testRecruit(up,side,c,n);});
        }
        std::cout << "ROSTER " << who << " " << n.total << "/" << eligibleRows
          << " captured=" << n.captured << " wide=" << n.wide << " single_nonliving=" << n.nonliving
          << " protected=" << n.protectedCount << " wounded=" << n.wounded << " shot_spent=" << n.shots
          << " cast_spent=" << n.casts << " max_stack_hp=" << n.maxHP << std::endl;
        measure(who, [&]{
            check(n.total == eligibleRows && n.total >= 120 && n.captured >= 40 && n.wide > 10 &&
                  n.nonliving > 10 && n.shots > 10 && n.casts >= 2, "incomplete roster");
            done(who + " one-hex roster restored, other targets receive melee only");
        });
    }
}
