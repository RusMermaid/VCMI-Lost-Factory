// SPDX-License-Identifier: GPL-2.0-or-later
#include "fixture.h"
#include "contract.h"
#include "safety.h"
#include "carry.h"
#include "limits.h"
#include "frames.h"
#include "edge.h"
#include "split.h"
#include "hazards.h"
#include "fan.h"
#include "works.h"
#include "choice.h"
#include "traits.h"
#include "mines.h"
#include "weakening.h"
#include "release_extra.h"
#include "removal.h"
#include "roster.h"
#include "formation.h"
#include "approach.h"
#include "concurrent.h"
#include "durations.h"
#include "waves.h"
#include "return_fields.h"
#include "exchange.h"
#include "continuity.h"
static void stats(){
    for(auto key:{baseKey,upKey,std::string("hota.factory:hotaCouatl"),std::string("hota.factory:crimsonCouatl"),std::string("core:boneDragon"),std::string("core:ghostDragon")}){
        auto c=creature(key);
        std::cout<<"STATS "<<key<<" "<<c->getNameSingularTranslated()<<" id="<<c->getIndex()<<" "
          <<c->getBaseAttack()<<" "<<c->getBaseDefense()<<" "<<c->getBaseHitPoints()<<" "<<c->getBaseDamageMin()<<"-"<<c->getBaseDamageMax()
          <<" gold="<<c->getRecruitCost(EGameResID::GOLD)<<" crystal="<<c->getRecruitCost(EGameResID::CRYSTAL)<<" mercury="<<c->getRecruitCost(EGameResID::MERCURY)<<" gems="<<c->getRecruitCost(EGameResID::GEMS)<<" sulfur="<<c->getRecruitCost(EGameResID::SULFUR)<<" spd="<<c->getBaseSpeed()<<" growth="<<c->getGrowth()<<" double="<<c->isDoubleWide()
          <<" AI="<<c->getAIValue()<<" fight="<<c->getFightValue()<<std::endl;
    }
}
static void single(){
    Scenario s;
    s.prepare();
    auto a=s.bite();
    check(s.validate(a),"primary attack validation");
    check(s.issue(a),"primary attack rejected");
    s.report();
    done("direct BattleAction execution");
}
int main(int argc,char **argv){
    try{
        CBasicLogConfigurator logger(VCMIDirs::get().userLogsPath()/"BayTest.txt",nullptr);
        logger.configureDefault();
        initializeBaseFilesystem(false);ModManager mods;
        auto library=std::make_unique<GameLibrary>();
        library->initializeFilesystem(mods.createSnapshot());library->initializeLibrary();
        setGameLibrary(std::move(library));
        std::cout<<"REGISTRY "<<LIBRARY->creh->size()<<" creatures"<<std::endl;
        stats();
        if(argc>1 && std::string(argv[1])=="traits")factoryTraits(argc>2 && std::string(argv[2])=="revised");
        if(argc>1 && std::string(argv[1])=="single")single();
        if(argc>1 && std::string(argv[1])=="clock")clockProbe(false,false);
        if(argc>1 && std::string(argv[1])=="wait")clockProbe(true,false);
        if(argc>1 && std::string(argv[1])=="all")pressureSuites();
        if(argc>1 && std::string(argv[1])=="limits")limits();
        if(argc>2 && std::string(argv[1])=="roll")chance(std::stoi(argv[2]));
        if(argc>2 && std::string(argv[1])=="art")exportCels(fs::path(argv[2]));
        if(argc>1 && std::string(argv[1])=="edge")edge();
        if(argc>1 && std::string(argv[1])=="split")splitOdds();
        if(argc>1 && std::string(argv[1])=="hazards")hazards();
        if(argc>2 && std::string(argv[1])=="fan")fan(std::stoi(argv[2])==100);
        if(argc>1 && std::string(argv[1])=="works"){dwellingRegistry(argc>2);constructionChoices(argc>2);}
        if(argc>1 && std::string(argv[1])=="placement")releaseDraws();
        if(argc>1 && std::string(argv[1])=="weaken")pressureLoss();
        if(argc>1 && std::string(argv[1])=="mines")mineSuite();
        if(argc>1 && std::string(argv[1])=="rates")configuredRates();
        if(argc>1 && std::string(argv[1])=="extra")extraTests();
        if(argc>1 && std::string(argv[1])=="removal")sacrificeChecks();
        if(argc>1 && std::string(argv[1])=="roster")roster();
        if(argc>1 && std::string(argv[1])=="carry")carryTest();
        if(argc>2 && std::string(argv[1])=="formation")formation(std::stoi(argv[2]));
        if(argc>2 && std::string(argv[1])=="approach")approach(std::stoi(argv[2]));
        if(argc>2 && std::string(argv[1])=="response")response(std::stoi(argv[2]));
        if(argc>1 && std::string(argv[1])=="concurrent")concurrent();
        if(argc>3 && std::string(argv[1])=="exchange")exchanges::checkAll(std::stoi(argv[2]),std::string(argv[3])=="overlay");
        if(argc>1 && std::string(argv[1])=="durations")timedConditions::sweep();
        if(argc>1 && std::string(argv[1])=="mass")massChecks::testAll();
        if(argc>2 && std::string(argv[1])=="venom")timedConditions::reference(argv[2]);
        if(argc>1 && std::string(argv[1])=="landing")returnsToField::run();
        if(argc>1 && std::string(argv[1])=="continuity")continuity::checkAll();
        if(failures) {std::cout<<"FAILED COUNT "<<failures<<std::endl;return 3;}
        std::cout<<"PASS COUNT "<<passed<<std::endl;return 0;
    }catch(const std::exception &e){
        std::cerr<<"CHECK FAILED "<<e.what()<<std::endl;return 2;
    }
}
