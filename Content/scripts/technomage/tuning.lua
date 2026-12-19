-- Both wards use their native Basic spell and target checks.
return {
    -- Metadata for the passive displacement only. No learnable SpellID.
    relocation = {level=3, school='fire'},
    ranges = {['lostfactory:technomage']=1, ['lostfactory:ferrokinetic']=2},
    protectionRounds = 3,
    feedback = true,
    trace = false
}
