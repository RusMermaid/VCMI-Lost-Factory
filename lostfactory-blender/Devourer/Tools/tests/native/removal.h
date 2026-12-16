// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
// Supply a wounded, genuinely legal first target so that rejecting the
// second one proves something. The spell helper enters VCMI's real
// canBeCastAt() through a side-matched AbilityCaster in passive mode.
static void sacrificeChecks() {
    for(bool up:{false,true}) for(auto side:{AT,DF}) {
        Scenario s(up,"core:monk",true,side,37,"core:archer");
        s.prepare();
        int d = side==AT?1:-1;
        s.battle.generateNewStack(4,CStackBasicDescriptor(creature("core:pikeman"),6),side,SlotID(6),Hex(8-2*d,2));
        auto *wounded=s.battle.getStack(4);
        wounded->localInit(&s.battle);
        int64_t injury=13;
        wounded->damage(injury);
        auto *normal=s.battle.getStack(2);
        auto *foe=s.battle.getStack(3);
        int64_t enemyInjury=13;
        foe->damage(enemyInjury);
        auto canSacrifice=[&](CStack *restore,CStack *victim){
            return spell(s,restore,40,{spells::Destination(restore),spells::Destination(victim)});
        };
        check(wounded->getCount()==5&&wounded->getFirstHPleft()==7,"control injury on Pikemen");
        check(canSacrifice(wounded,normal),"eligible second target blocked");
        check(canSacrifice(foe,s.other),"captive before attack should be legal for its own side");
        check(!canSacrifice(wounded,s.actor),"unloaded mechanical accepted as sacrifice");
        check(s.play(s.bite()),"cannot initiate sacrifice test");
        missing(s);
        check(canSacrifice(wounded,normal),"positive control lost");
        check(!canSacrifice(wounded,s.actor),"holder can be removed by Sacrifice");
        check(!canSacrifice(foe,s.other),"invalid battle position accepted by Sacrifice");
        check(!canSacrifice(s.other,foe),"inactive restored stack accepted by Sacrifice");
        advanceOthers(s,0,3);
        s.report();
        check(!s.other->isGhost()&&s.other->getAvailableHealth()==1103,"bad release on Sacrifice probe");
        check(canSacrifice(foe,s.other),"returned unit should be selectable again");
        done("Sacrifice controls on wounded first target, both directions, loaded and empty mechanical, captive and returned");
    }
}
