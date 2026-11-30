import sys
sys.path.append("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")
# sys.path.append("/Users/anna/Desktop/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")

import os
os.chdir("//Users/gureckisadmin/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")
# os.chdir("/Users/anna/Desktop/Dropbox/NYU/ActiveCausalLearning - GIT/exp 4/Data")



trials = pd.read_csv("trialdata5.csv")
blocks = pd.read_csv("blockdata5.csv")
subjects = pd.read_csv("subjectsdata5.csv")
numsubjects = max(trials['subjectno'])



varsByComp = pd.read_csv("varsByComp2.csv")

# paradigm = 'onoff'
# discreteVals = ['#993333','#339999']
# causalStrength = .8
# nodeNames1 = ['N1','N2','N3','N4']
# nodeNames2 = ['N1','N2','N3']

# states1 = getStates(nodeNames1,discreteVals)
# states2 = getStates(nodeNames2,discreteVals)

# comparisons = [['CC','CE'],['CC','CC1'], ['CC1','CE'], ['CE','CE1'],['CE','Chain'],['CE','ChaintoEnd'],['CE','ChainMidR'], ['CC','Chain'],['CC','ChaintoEnd'],['CC','ChainMidR'], ['Chain','ChaintoEnd'],['Chain','ChainMidR'],['Chain','ChainMidL'], ['Chain','ChainRev'],['Chain','ChainRevEnd'],['CC','OneLink21'], ['CC','OneLink13'], ['CC','OneLink12'], ['CE','OneLink21'], ['CE','OneLink13'], ['CE','OneLink12'], ['Chain','OneLink12'], ['Chain', 'OneLink13'], ['Chain', 'OneLink23'], ['Chain', 'OneLink21'], ['Chain','OneLink31'], ['Chain','OneLink32']]
# comparisons.sort()


# allgraphs = np.unique(np.array(comparisons)).tolist()
# allgraphs.sort()

# nodeNames = ['N1','N2','N3']
# states = getStates(nodeNames,discreteVals)
# priorG = [.5,.5]

# likelihoods = get_likelihoods(paradigm,allgraphs, nodeNames,discreteVals,states,causalStrength)

# # strcomparisons1 = trials['comparisontype'][trials['newn4']!='none'].unique()
# # strcomparisons2 = trials['comparisontype'][trials['newn4']=='none'].unique()

# #  Get likelihods for all graphs 
# likelihoods = get_likelihoods(paradigm,allgraphs, nodeNames,discreteVals,states,causalStrength)
# likelihoods1 = get_likelihoods(paradigm,allgraphs, nodeNames,discreteVals,states,1)

# # Get 
# numlinks = np.zeros(len(comparisons))
# for c in comparisons:
#     for g in c:
#         [_,parents] = build_graph(paradigm, discreteVals,g,nodeNames,.8,states[0],[])
#         numlinks[comparisons.index(c)] += sum([len(val) if len(val)>0 else 0 for val in parents.values()])

# np.savetxt("numlinks.csv", np.array(numlinks), delimiter=",")

# #  Comparison Names
# compNames = [x[0]+' vs. '+x[1] for x in comparisons]

# trials['comparisontype'] = ''
# for t in range(len(trials)):
#   names = [compNames[i] if (trials['hyp1'][t] in comparisons[i] and trials['hyp2'][t] in comparisons[i]) else '' for i in range(len(comparisons))]
#   trials['comparisontype'][t] = max(names)



#################################
### Get data for model fitting ##
#################################

# trials['IGllh'] = 0.0
# trials['IG1llh'] = 0.0
# trials['ECllh'] = 0.0
# trials['LCllh'] = 0.0
# trials['LSllh'] = 0.0
# trials['IGACC'] = 0.0
# trials['ECACC'] = 0.0
# trials['LCACC'] = 0.0
# trials['PTllh'] = 0.0
# trials['tempParamIG'] = 0.0
# trials['tempParamIG1'] = 0.0
# trials['tempParamEC'] = 0.0
# trials['tempParamLC'] = 0.0
# trials['tempParamECLC'] = 0.0

nodeNames = ['N1','N2','N3']

IGOptionsAll = []
ECOptionsAll = []
allChoices = []
LCOptionsAll = []
LCPTToptionsAll = []
PTOptionsAll = []
PGOptionsAll = []



for s in range(numsubjects+1):
    trialdata = trials[:][(trials['subjectno'] == s) &( trials['trialno']==1)]
    notrials = trialdata.shape[0]
    subjChoices = []
    IGOptions = []
    LCOptions = []
    PTOptions = []
    PGOptions = []
    # tempIG = optimize.fmin(func,1,args=(np.array(IGChoices),np.array(IGOptions)))
    trialsInd = (trials['subjectno']==s) & (trials['trialno'] == 1)

    for ind, row in trialdata.iterrows():
        # trialsInd = (trials['subjectno']==s) & (trials['trialno'] == trialdata['trialno'][ind]) & (trials['blockno'] == trialdata['blockno'][ind])
        if trialdata['trialno'][ind] == 1:


            # Intervention details
            intNode = trialdata['intnode'][ind]
            intColor = trialdata['intervention'][ind]
            #  Save choice ( by subject and for everyone)
            subjChoices.append(nodeNames.index(intNode))
            allChoices.append(nodeNames.index(intNode))
            # pdb.set_trace()
            indComp = (varsByComp['Comparisontype'] == trialdata['comparisontype'][ind])

            # Information Gain
            IG  = varsByComp['IG'][indComp]
            IGOptions.append(IG)
            IGOptionsAll.append(IG)

            # Information Gain
            PG  = varsByComp['PG'][indComp]
            PGOptions.append(PG)
            PGOptionsAll.append(PG)

            # Link Comparison 
            LC  = varsByComp['LC'][indComp]
            LCOptions.append(np.array(LC))
            LCOptionsAll.append(np.array(LC))

            # condAll.append(trialdata['delay'][ind])


            #  How many hypotheses' total activity can be observed?
            PTMax = varsByComp['propTotalMax'][indComp]

            PTOptions.append(PTMax)
            PTOptionsAll.append(PTMax)


#####################################################
###########  Data for Jags in R: ####################
#####################################################

# allChoices = pd.DataFrame(allChoices, columns=['choices'])
# allChoices.to_csv("allChoices.csv")
# np.savetxt("allChoices.csv", np.array(allChoices), delimiter=",")
test =  [IGOptionsAll[i].values for i in range(len(IGOptionsAll))]
columns = ['IG-N1','IG-N2', 'IG-N3']
columns = ['N1','N2', 'N3']

IGOptionsDF = pd.DataFrame(test, columns =columns )
IGOptionsDF.to_csv("IGOptionsAll.csv")



test =  [PTOptionsAll[i].values for i in range(len(PTOptionsAll))]
columns = ['PTS-N1','PTS-N2', 'PTS-N3']
columns = ['N1','N2', 'N3']

PTCatOptionsDF = pd.DataFrame(test, columns =columns )
PTCatOptionsDF.to_csv("PTOptionsAll.csv")


test =  [PGOptionsAll[i].values for i in range(len(PGOptionsAll))]
columns = ['PG-N1','PG-N2', 'PG-N3']
columns = ['N1','N2', 'N3']

PGOptionsDF = pd.DataFrame(test, columns =columns )
PGOptionsDF.to_csv("PGOptionsAll.csv")




ind = (trials['trialno'] == 1 )
subjectNo = np.array(trials['subjectno'][ind])
subjectNo.astype(int)
# subjectNo = pd.Series(subjectNo)
# subjectNo.to_csv("subjectno.csv",header = True)
# # np.savetxt("subjectNo.csv", subjectNo, delimiter=",")



twocols = {'choices' : allChoices, 'subjects' : subjectNo.tolist()}
modelData = pd.DataFrame(twocols)
modelData.to_csv("allChoices.csv")

AllData = IGOptionsDF.join(PTCatOptionsDF,rsuffix= 'PTS').join(PGOptionsDF,rsuffix= 'PG').join(pd.DataFrame(subjectNo,columns=['subjectno'])).join(pd.DataFrame(modelData['choices'],columns=["choices"]))
validInd = trials['trialno']==1

AllData[validInd].to_csv("AllData.csv")


