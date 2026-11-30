import sys
sys.path.append("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")
sys.path.append("/Users/anna/Desktop/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")

sys.path.append("/Users/gureckisadmin/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")


import os
os.chdir("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")
os.chdir("/Users/anna/Desktop/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")
os.chdir("/Users/gureckisadmin/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")

import dataHandling
comparisons = [['CC','CE'],['CC','CC1'], ['CC1','CE'], ['CE','CE1'],['CE','Chain'],['CE','ChaintoEnd'],['CE','ChainMidR'], ['CC','Chain'],['CC','ChaintoEnd'],['CC','ChainMidR'], ['Chain','ChaintoEnd'],['Chain','ChainMidR'],['Chain','ChainMidL'], ['Chain','ChainRev'],['Chain','ChainRevEnd'],['CC','OneLink21'], ['CC','OneLink13'], ['CC','OneLink12'], ['CE','OneLink21'], ['CE','OneLink13'], ['CE','OneLink12'], ['Chain','OneLink12'], ['Chain', 'OneLink13'], ['Chain', 'OneLink23'], ['Chain', 'OneLink21'], ['Chain','OneLink31'], ['Chain','OneLink32']]
comparisons.sort()
import pdb
import numpy as np
from scipy import stats
from scipy import optimize
import matplotlib.pyplot as plt
import pickle
import pandas as  pd
from infogain import *
from random import choice
# import pandas.rpy.common as com


# dataHandling.getData([5],comparisons)

# trials = pickle.load( open( "trialsfiltered5.p", "rb" ) )
# blocks = pickle.load( open( "blocksfiltered5.p", "rb" ) )
# subjects = pickle.load( open( "subjectsfiltered5.p", "rb" ) )

trials = pd.read_csv("trialdata5.csv")
blocks = pd.read_csv("blockdata5.csv")
subjects = pd.read_csv("subjectsdata5.csv")
numsubjects = max(trials['subjectno'])





PartStats = pd.read_csv("ParticipantStats.csv")
ageInd = PartStats['field']=='age'
gendInd = PartStats['field']=='gender'
eduInt =  PartStats['field']=='education'

age =( PartStats['value'][ageInd] ).tolist()
gender =(PartStats['value'][gendInd] ).tolist()
education = (PartStats['value'][eduInt] ).tolist()
degree = [1 if education[i] in ['bachelors ','masters ','doctor ', 'somegrad '] else 0 for i in range(len(education))]

Demographics = pd.DataFrame({'age': age, 'gender':gender, 'degree':degree})
Demographics.to_csv('Demographics.csv')


########################################################################
##################  Likelihood functions (for later)
########################################################################

def negloglikSM(temp,choices,options,output = 1):
    pchoice = np.zeros(shape = (len(choices),))
    for c in range(len(choices)):
        pchoice[c] = softMax(options[c][choices[c]],options[c],temp)
    # pdb.set_trace()
    if output ==1:
        return - np.sum(np.log(pchoice))
    else:
        return np.log(pchoice)

def negloglikModel( params,choices,X,output = 1):
    options = [np.zeros(3,) for c in range(len(choices))]
    #  If temperature parameter is included, grab it here and remmove from paramsotherwise use default
    # temp = 1
    temp = params[0]

    if len(params)>1:
        params = params[1:]
    else:
        params = [1]* len(X)
    # pdb.set_trace()
    for c in range(len(choices)):
        for param, x in zip(params,X):
            options[c] += param * x[c]

    pchoice = np.zeros(shape = (len(choices),))
    # pdb.set_trace()
    for c in range(len(choices)):
        # pchoice[c] = softMax(options[c][choices[c]],options[c],temp)
        pchoice[c]  =  softMax(options[c][choices[c]],options[c],temp)
    if output ==1:
        return - np.sum(np.log(pchoice))
    else:
        return np.log(pchoice)




def negloglikByPrior(params,choices,states,compNames,compTypes,allCompNames,allcomparisons,graphtypes,likelihoods,output = 1):
    temp = params[0]
    causalStrength = .8
    priors = params[1:]
    allgraphs = np.unique(np.array(comparisons)).tolist()
    likelihoods = get_likelihoods(paradigm,allgraphs, nodeNames,discreteVals,states,causalStrength)

    if sum(np.array(priors)>0) != len(priors):
        return 10000
    predictions = []
    # compTypes=compTypes.tolist()
    for ind in range(len(allcomparisons)):
        
        graphs = allcomparisons[ind]
        gTypes = [graphtypes[g] for g in graphs]
        priorG = np.array([priors[t] for t in gTypes])
        priorG = priorG/sum(priorG)

        [optimalIntervention,infogainfromOptimal, expInformations, interventions] = optimal_intervention(states,graphs,0,nodeNames,discreteVals,likelihoods,priorG)

        infogains = np.array(expInformations)[np.array(zip(*interventions)[1]) == discreteVals[1]]
        predictions.extend(infogains / sum(infogains))
    predictions = np.array(predictions)
    options = [np.zeros(3,) for c in range(len(choices))]
    #  If temperature parameter is included, grab it here and remmove from params otherwise use default

    # Predictions for all choices
    pchoice = np.zeros(shape = (len(choices),))
    for c in range(len(choices)):
        # graphs = comparisons[compNames.index(compTypes[c])]
        ipred = np.array(allCompNames) == compTypes[c]
        preds = predictions[ipred]
        # pdb.set_trace()
        pchoice[c]  =  softMax(preds[choices[c]],preds,temp)

    if output ==1:
        return - np.sum(np.log(pchoice))
    else:
        return np.log(pchoice)


def negloglikByCausalStrength(params,choices,states,compNames,compTypes,allCompNames,allcomparisons,likelihoods,output = 1):
    temp = params[0]
    causalStrength = params[1]
    priorG = [.5,.5]

    # priors = params[1:]
    allgraphs = np.unique(np.array(comparisons)).tolist()
    likelihoods = get_likelihoods(paradigm,allgraphs, nodeNames,discreteVals,states,causalStrength)

    predictions = []
    # compTypes=compTypes.tolist()
    for ind in range(len(allcomparisons)):
        graphs = allcomparisons[ind]

        [optimalIntervention,infogainfromOptimal, expInformations, interventions] = optimal_intervention(states,graphs,0,nodeNames,discreteVals,likelihoods,priorG)

        infogains = np.array(expInformations)[np.array(zip(*interventions)[1]) == discreteVals[1]]
        predictions.extend(infogains / sum(infogains))
    predictions = np.array(predictions)
    options = [np.zeros(3,) for c in range(len(choices))]
    #  If temperature parameter is included, grab it here and remmove from paramsotherwise use default
    
    # Predictions for all choices
    pchoice = np.zeros(shape = (len(choices),))
    for c in range(len(choices)):
        # graphs = comparisons[compNames.index(compTypes[c])]
        ipred = np.array(allCompNames) == compTypes[c]
        preds = predictions[ipred]
        # pdb.set_trace()
        pchoice[c]  =  softMax(preds[choices[c]],preds,temp)

    if output ==1:
        return - np.sum(np.log(pchoice))
    else:
        return np.log(pchoice)



def negloglikAdjllh(params,choices,states,compNames,compTypes,allCompNames,allcomparisons,graphtypes,likelihoods,output = 1):
    # temp = params[0]
    temp = 1
    const = params[0]
    # priors = params[1:]
    allgraphs = np.unique(np.array(comparisons)).tolist()
    altlikelihoods = adjustedLikelihood (likelihoods, allgraphs,nodeNames, const)
    likelihoods = [likelihoods,altlikelihoods]

    predictions = []
    # compTypes=compTypes.tolist()
    for ind in range(len(allcomparisons)):       
        graphs = allcomparisons[ind]
        priorG = [1.0/len(graphs)] *len(graphs)
        [optimalIntervention,infogainfromOptimal, expInformations, interventions] = optimal_intervention(states,graphs,0,nodeNames,discreteVals,likelihoods,priorG)

        infogains = np.array(expInformations)[np.array(zip(*interventions)[1]) == discreteVals[1]]
        predictions.extend(infogains / sum(infogains))
    predictions = np.array(predictions)
    options = [np.zeros(3,) for c in range(len(choices))]
    #  If temperature parameter is included, grab it here and remmove from paramsotherwise use default

    # Predictions for all choices
    pchoice = np.zeros(shape = (len(choices),))
    for c in range(len(choices)):
        # graphs = comparisons[compNames.index(compTypes[c])]
        ipred = np.array(allCompNames) == compTypes[c]
        preds = predictions[ipred]
        # pdb.set_trace()
        pchoice[c]  =  softMax(preds[choices[c]],preds,temp)

    if output ==1:
        return - np.sum(np.log(pchoice))
    else:
        return np.log(pchoice)


# def interventionFinder (maxTotalActivity,LC,IG,overlap,nodeNames):

# irepresNodes = np.array([True if i==max(maxActByNode) else False  for i in maxActByNode])
# representNodes = np.array(nodeNames)[irepresNodes].tolist()
# restNodes = np.array(nodeNames[:])
# #  Randomly choose one of the representative nodes


 
# while len(representNodes)>0 or len(restNodes)>0:
#     if len(representNodes)>0:
#         node = choice(representNodes)
#         representNodes.remove(node)
#         restNodes.remove(node)
#         iNode = nodeNames.index(node)

#         #  
#         if (LC[iNode] > 0  and np.random.rand() < .95) or (LC[iNode] == 0 and np.random.rand() > .95):
#             break
#     else:
#         node = choice(representNodes)
#         restNodes.remove(node)
#         iNode = nodeNames.index(node)





#         elseif 
#     elif overlap[iNode]>1:
#         #  Switch with probability 
#         switch = np.random.binomial(1, .3, size=None)
#         if switch == 1:
#             iNode = infogains == max(infogains)
#             node = choice(nodeNames[iNode])

# varsByComp['Freq']








########################################################################
##################  Get details of the task 
########################################################################
paradigm = 'onoff'
discreteVals = ['#993333','#339999']
causalStrength = .8
nodeNames1 = ['N1','N2','N3','N4']
nodeNames2 = ['N1','N2','N3']

states1 = getStates(nodeNames1,discreteVals)
states2 = getStates(nodeNames2,discreteVals)

comparisons = [['CC','CE'],['CC','CC1'], ['CC1','CE'], ['CE','CE1'],['CE','Chain'],['CE','ChaintoEnd'],['CE','ChainMidR'], ['CC','Chain'],['CC','ChaintoEnd'],['CC','ChainMidR'], ['Chain','ChaintoEnd'],['Chain','ChainMidR'],['Chain','ChainMidL'], ['Chain','ChainRev'],['Chain','ChainRevEnd'],['CC','OneLink21'], ['CC','OneLink13'], ['CC','OneLink12'], ['CE','OneLink21'], ['CE','OneLink13'], ['CE','OneLink12'], ['Chain','OneLink12'], ['Chain', 'OneLink13'], ['Chain', 'OneLink23'], ['Chain', 'OneLink21'], ['Chain','OneLink31'], ['Chain','OneLink32']]

G1 = [['CC','OneLink21'], ['CE','OneLink12'], ['Chain', 'OneLink21'], ['Chain','OneLink32'],['CC','CC1'], ['CC','Chain'],['Chain','ChainMidL'],['CE','Chain'],['Chain','ChaintoEnd']]
G2 = [['CC','OneLink13'],['CE','OneLink21'], ['Chain', 'OneLink13'],['Chain','OneLink31'] , ['CC1','CE'],['CC','ChainMidR'], ['CE','ChaintoEnd'],['CE','ChainMidR'],['Chain','ChainRev']]
G3 = [['CC','OneLink12'], ['CE','OneLink13'], ['Chain', 'OneLink23'], ['Chain','OneLink12'], ['CC','CE'],['CC','ChaintoEnd'],['CE','CE1'],['Chain','ChainMidR'],['Chain','ChainRevEnd']]
groups = [G1,G2,G3]

comparisons.sort()
allgraphs = np.unique(np.array(comparisons)).tolist()
allgraphs.extend(['CE3','CC3'])
allgraphs.sort()
types = [0,0,0,1,1,1,2,2,2,2,2,2,3,3,3,3,3,3]
graphtypes = dict(zip(allgraphs, types))

nodeNames = ['N1','N2','N3']
states = getStates(nodeNames,discreteVals)
priorG = [.5,.5]

likelihoods = get_likelihoods(paradigm,allgraphs, nodeNames,discreteVals,states,causalStrength)

strcomparisons1 = trials['comparisontype'][trials['newn4']!='none'].unique()
strcomparisons2 = trials['comparisontype'][trials['newn4']=='none'].unique()

#  Get likelihods for all graphs 
likelihoods = get_likelihoods(paradigm,allgraphs, nodeNames,discreteVals,states,causalStrength)
likelihoods1 = get_likelihoods(paradigm,allgraphs, nodeNames,discreteVals,states,1)

# Get 
numlinks = np.zeros(len(comparisons))
for c in comparisons:
    for g in c:
        [_,parents] = build_graph(paradigm, discreteVals,g,nodeNames,.8,states[0],[])
        numlinks[comparisons.index(c)] += sum([len(val) if len(val)>0 else 0 for val in parents.values()])

np.savetxt("numlinks.csv", np.array(numlinks), delimiter=",")

# ##### Get likelihoods where representative states' probabilities are increased by a constant const
def adjustedLikelihood (likelihoods, allgraphs,nodeNames, const):
    theselikelihoods = copy.deepcopy(likelihoods)
    for g in allgraphs:
        # pdb.set_trace()
        gtype = graphtypes[g]
        # Unless it's CE
        if gtype  in [0,2,3]: 
            [_,allParents] = build_graph(paradigm, discreteVals,g,nodeNames,causalStrength,states[0],'#339999')
            allChildren = getChildren(allParents)
            # Get intervention node that will trigger whole network
            for n in allParents.keys():
                if (allParents[n] == []) & (len(allChildren[n])>0):
                    node = n
            nodechildren = allChildren[node]
            for c in nodechildren:
                if allChildren[c] == []:
                    children = nodechildren
                else:
                    children = nodechildren + allChildren[c]
            OnNodes = [node]+children
            OffNodes = list(set(nodeNames).difference(OnNodes))

            for s in states:
                iOn = [True if s[o] == '#339999' else False for o in OnNodes]
                iOff = [True if s[o] == '#993333' else False for o in OffNodes]
                if (sum(iOn) == len(OnNodes)) & (sum(iOff) == len(OffNodes)):
                    state = states.index(s)

            theselikelihoods[g][node]['#339999'][0][state] = theselikelihoods[g][node]['#339999'][0][state] + const
            theselikelihoods[g][node]['#339999'][0] = (np.array(theselikelihoods[g][node]['#339999'][0] ) / sum(theselikelihoods[g][node]['#339999'][0] )).tolist()
    return theselikelihoods

           



########################################################################
##################  Build df with all comparisontypes, interventions, 
################## and scores on models and other DVS 
########################################################################

#  Comparison Names
compNames = [x[0]+' vs. '+x[1] for x in comparisons]
#  All nodeNames (repeated for each comparison)
allNodeNames = nodeNames * len(comparisons)
rowNames = []
allCompNames = []
for c in compNames:
    rowNames.extend([n + ': ' + c for n in nodeNames])
    allCompNames.extend([c for n in nodeNames])
colnames = ['overlap','propTotalSum','propTotalCat','propTotalMax','propTotalcount','LC','IG','IG1','IGllhAdj','IGAll', 'EC','ECCat','graphTested']
#  Build df:
data = np.zeros((len(rowNames),len(colnames)))
varsByComp = pd.DataFrame(data,index = rowNames, columns = colnames)
#  Add columns with comp type and intervention node for indexing
varsByComp['Node'] = allNodeNames
varsByComp['Comparisontype'] = allCompNames
iprevState = 0
priorAlt = .99

#  Get predictions of models/DVs
for c in compNames:
    graphs = comparisons[compNames.index(c)]
    ind = varsByComp['Comparisontype'] == c

    # Information Gain with everything
    IGpriorG = np.zeros(len(allgraphs))
    itheseG = np.array([True if allgraphs[i] in graphs else False for i in range(len(allgraphs)) ])
    IGpriorG[itheseG] = priorAlt/2
    IGpriorG[itheseG == False] = (1-priorAlt) /len(IGpriorG[itheseG==False]) 
    IGpriorG = IGpriorG.tolist()
    # pdb.set_trace()
    [optimalIntervention,infogainfromOptimal, expInformations, interventions] = optimal_intervention(states,allgraphs,iprevState,nodeNames,discreteVals,likelihoods,IGpriorG)


    infogains = np.array(expInformations)[np.array(zip(*interventions)[1]) == discreteVals[1]]
    varsByComp['IGAll'][ind] = infogains / sum(infogains)

    # Information Gain
    [optimalIntervention,infogainfromOptimal, expInformations, interventions] = optimal_intervention(states,graphs,iprevState,nodeNames,discreteVals,likelihoods,priorG)

    infogains = np.array(expInformations)[np.array(zip(*interventions)[1]) == discreteVals[1]]
    varsByComp['IG'][ind] = infogains / sum(infogains)


    # # Information Gain
    # [optimalIntervention,infogainfromOptimal, expInformations, interventions] = optimal_intervention(states,graphs,iprevState,nodeNames,discreteVals,[likelihoods,newlllh],priorG)

    # infogains = np.array(expInformations)[np.array(zip(*interventions)[1]) == discreteVals[1]]
    # varsByComp['IGllhAdj'][ind] = infogains / sum(infogains)


    # Information Gain with causal strength of 1
    [optimalIntervention,infogainfromOptimal, expInformations, interventions] = optimal_intervention(states,graphs,iprevState,nodeNames,discreteVals,likelihoods1,priorG)

    infogains = np.array(expInformations)[np.array(zip(*interventions)[1]) == discreteVals[1]]
    varsByComp['IG1'][ind] = infogains / sum(infogains)


    # Exp Number of changes
    [x, expChangeNAIVE, expChange,interventions] = mostchange_intervention(states,graphs,iprevState,nodeNames,discreteVals,likelihoods,priorG)

    EC = np.array(expChange)[np.array(zip(*interventions)[1]) == discreteVals[1]]
    varsByComp['EC'][ind] = EC/sum(EC)
    varsByComp['ECCat'][ind] = EC>0

    # Link Comparison 
    [expChildren,expParents,expNeighbors,numDifferentLinks] = count_links(paradigm, graphs, discreteVals,nodeNames,causalStrength,states, priorG)
    # numDifferentLinks = [1.0 if i>0 else 0.0 for i in numDifferentLinks]

    varsByComp['LC'][ind] = np.array(numDifferentLinks) / sum(numDifferentLinks)
    # Ovelap
    [effectOverlap,numpossible] = effect_overlap(graphs,paradigm, discreteVals,nodeNames, [], causalStrength,states)
    if sum(effectOverlap) > 0.0:
        effectOverlap = np.array(effectOverlap) / sum(effectOverlap)
    varsByComp['overlap'][ind] = effectOverlap
    individualChanges = mostchange_intervention(states,graphs,iprevState,nodeNames,discreteVals,likelihoods1,priorG)[0]
    individualChanges = np.array(individualChanges)[np.array(zip(*interventions)[1]) == discreteVals[1]]

    #  For each node for each graph what proportion of possible changes in the network can in principle be observed from intervention?
    propTotalActivity = np.array([np.array(individualChanges[x]/np.array(numpossible)) for x in range(len(individualChanges))])
    infInd = propTotalActivity > 100
    propTotalActivity[infInd] = 0.0

    #  How many hypotheses' total activity can be observed?
    totalActByNode = np.array([sum(propTotalActivity[i]) for i in range(len(propTotalActivity))])
    maxActByNode = np.array([max(propTotalActivity[i]) for i in range(len(propTotalActivity))])
    numActByNode = np.array([sum(propTotalActivity[i][propTotalActivity[i]==1]) for i in range(len(propTotalActivity))])
    # if 2 in totalActByNode:
    #     pdb.set_trace()
    totalActByNodeCat = np.array([1 if 1 in propTotalActivity[i] else 0 for i in range(len(propTotalActivity))])
    varsByComp['propTotalSum'][ind] = totalActByNode/sum(totalActByNode)
    varsByComp['propTotalCat'][ind] = totalActByNodeCat
    varsByComp['propTotalMax'][ind] = maxActByNode/sum(maxActByNode)
    varsByComp['propTotalcount'][ind] = numActByNode/sum(numActByNode)
    varsByComp['graphTested'][ind] =  [1.0 if propTotalActivity[i][0]>propTotalActivity[i][1] else 2.0 if propTotalActivity[i][1]>propTotalActivity[i][0] else 0.0 for i in range(len(propTotalActivity))]






####################################################################################################################################



################################################################
###########  Model comparisons:###################################
########### Calculate likelihood of each observation given each model
##########################################################################


trials['IGllh'] = 0.0
trials['IG1llh'] = 0.0
trials['ECllh'] = 0.0
trials['LCllh'] = 0.0
trials['LSllh'] = 0.0
trials['IGACC'] = 0.0
trials['ECACC'] = 0.0
trials['LCACC'] = 0.0
trials['PTllh'] = 0.0
trials['tempParamIG'] = 0.0
trials['tempParamIG1'] = 0.0
trials['tempParamEC'] = 0.0
trials['tempParamLC'] = 0.0
trials['tempParamECLC'] = 0.0


propTotalSum = []
propTotalCat = []
propTotalMax  = []
propTotalcount  = []
overlap = []
IGOptionsAll = []
IGOptionsAll1 = []
ECOptionsAll = []
PGOptionsAll = []
ECCatAll = []
allChoices = []
LCOptionsAll = []
LCPTToptionsAll = []



for s in range(numsubjects+1):
    trialdata = trials[:][(trials['subjectno'] == s) &( trials['trialno']==1)]
    notrials = trialdata.shape[0]
    subjChoices = []
    IGOptions = []
    IGOptions1 = []
    ECOptions = []
    LCOptions = []
    ECLCOptions = []
    LSOptions = []
    PTOptions = []
    PGOptions = []

    # tempIG = optimize.fmin(func,1,args=(np.array(IGChoices),np.array(IGOptions)))
    trialsInd = (trials['subjectno']==s) & (trials['trialno'] == 1)

    for ind, row in trialdata.iterrows():
        # trialsInd = (trials['subjectno']==s) & (trials['trialno'] == trialdata['trialno'][ind]) & (trials['blockno'] == trialdata['blockno'][ind])
        if trialdata['trialno'][ind] == 1:
            # #  Get current exp prior
            # if trialdata['trialno'][ind] == 1:
            #     priorG = [.5,.5]
            # else:
            #     firstgprior = trialdata['newprior'][ind-1]
            #     priorG = [firstgprior, 1-firstgprior]
            # iprevState = int(trialdata['iprevState'][ind])
            # icurrentState = int(trialdata['icurrentState'][ind])

            # graphs = [trialdata['hyp1'][ind], trialdata['hyp2'][ind]]

            # if trialdata['newn4'][ind] == 'none':
            #     nodeNames = nodeNames2
            #     states = states2
            # else:
            #     nodeNames = nodeNames1
            #     states = states1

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

            # Probability Gain
            PG  = varsByComp['PG'][indComp]
            PGOptions.append(PG)
            PGOptionsAll.append(PG)

            # Information Gain with causal strength 1
            IG1  = varsByComp['IG1'][indComp]
            IGOptions1.append(IG1)
            IGOptionsAll1.append(IG1)

            # Exp Number of changes
            EC  = varsByComp['EC'][indComp]
            ECOptions.append(EC)
            ECOptionsAll.append(EC)
            ECCatAll.append(EC>0)

            # Link Comparison 
            LC  = varsByComp['LC'][indComp]
            LCOptions.append(np.array(LC))
            LCOptionsAll.append(np.array(LC))


            ######### Get node features
            # pdb.set_trace()
            OL  = varsByComp['overlap'][indComp]
            overlap.append(OL)

            #  How many hypotheses' total activity can be observed?
            PTSum = varsByComp['propTotalSum'][indComp]
            PTMax = varsByComp['propTotalMax'][indComp]
            propTotalSum.append(PTSum)

            PTCat =  varsByComp['propTotalCat'][indComp]
            PTcount =  varsByComp['propTotalcount'][indComp]
            propTotalCat.append(PTCat)
            propTotalMax.append(PTMax)
            PTOptions.append(PTMax)
            propTotalcount.append(PTcount)

            #  Add specific model predictions


    # Add fitted parameter values to trials
    tempIG = optimize.fmin(negloglikSM,1,args=(np.array(subjChoices),np.array(IGOptions)))
    tempIG1 = optimize.fmin(negloglikSM,1,args=(np.array(subjChoices),np.array(IGOptions1)))
    tempEC = optimize.fmin(negloglikSM,1,args=(np.array(subjChoices),np.array(ECOptions)))
    tempLC = optimize.fmin(negloglikSM,1,args=(np.array(subjChoices),np.array(LCOptions )))
    tempPT = optimize.fmin(negloglikSM,1,args=(np.array(subjChoices),np.array(PTOptions )))
    trials['tempParamIG'][trialsInd] = tempIG[0]
    trials['tempParamIG1'][trialsInd] = tempIG1[0]
    trials['tempParamEC'][trialsInd] = tempEC[0]
    trials['tempParamLC'][trialsInd] = tempLC[0]

    #  And add likelihoods for each trial
    trials['IGllh'][trialsInd] = negloglikSM(tempIG,np.array(subjChoices),np.array(IGOptions),output = 2)
    trials['LCllh'][trialsInd] = negloglikSM(tempLC,np.array(subjChoices),np.array(LCOptions),output = 2)
    trials['IG1llh'][trialsInd] = negloglikSM(tempIG1,np.array(subjChoices),np.array(IGOptions1),output = 2)
    trials['ECllh'][trialsInd] = negloglikSM(tempEC,np.array(subjChoices),np.array(ECOptions),output = 2)
    trials['PTllh'][trialsInd] = negloglikSM(tempPT,np.array(subjChoices),np.array(PTOptions),output = 2)


for t in range(len(trials)):
    intNode = trialdata['intnode'][t]
trials['LCPTModelPreds'] = []

#### Plot comparisons
comp1 = subjects['IGllh']
comp2 = subjects['ECllh']

IGBetterInd = comp1 >comp2

nanind = ~(np.isnan(comp1))
stats.pearsonr(comp1[nanind],subjects['avgemissedinfogain'][nanind])
plt.scatter(comp1[IGBetterInd],comp2[IGBetterInd],color = 'g')
plt.scatter(comp1[IGBetterInd== False],comp2[IGBetterInd== False], color = 'r')
plt.xlabel('LLH Information Gain')
plt.ylabel('LLH Expected Changes')
# plt.ylim(-50,-20)
# plt.xlim(-50,-20)
# plt.ylim(0,1)
# plt.xlim(0,1)

plt.show()



################################################################
###########  Model comparisons:###################################
########### Calculate likelihood of each observation given each model
##########################################################################

#########

compTypes = trials['comparisontype'][trials['trialno']==1].tolist()

# Testing log likelihood calculations
test1 = negloglikByCausalStrength([1,.8],allChoices,states,compNames,compTypes,allCompNames,comparisons,likelihoods)
test2 = negloglikByPrior([1.0,1.0,1.0,1.0,1.0],allChoices,states,compNames,compTypes,allCompNames,comparisons,graphtypes,likelihoods)



#  Vary likelihoods (include adjusted version that increases p of representative outcomes)
test = negloglikAdjllh([0], allChoices,states,compNames,compTypes,allCompNames,allcomparisons,graphtypes,likelihoods)

likadjustparams = optimize.fmin(negloglikAdjllh,[0],args = [allChoices,states,compNames,compTypes,allCompNames,allcomparisons,graphtypes,likelihoods])
newlllh = adjustedLikelihood(likelihoods, allgraphs,nodeNames, .5)

#  Vary Causal Strength
CSparams =  optimize.fmin(negloglikByCausalStrength,[1,.8],args = [allChoices,states,compNames,compTypes,allCompNames,comparisons,likelihoods])


#  Vary Priors
constraint = lambda priors:  1 if (sum(np.array(priors[1:])>0) == len(priors[1:])) else -1
priorparams =  optimize.fmin_cobyla(negloglikByPrior,[1.0,1.0,1.0,1.0,1.0],cons = constraint,consargs = [],args = [allChoices,states,compNames,compTypes,allCompNames,comparisons,graphtypes,likelihoods])

test2 = 
negloglikModel([.37],allChoices,[IGOptionsAll],output = 1)
# cons = lambda  priors:  [prior >0 for i in priors]
#########

neglllh = [0] *6

#  IG Only
params,neglllh[0],_,_,_ = optimize.fmin(negloglikModel,[1],args=(allChoices,[IGOptionsAll]),full_output = 1)
#  Prop Total only
params2,neglllh[1],_,_,_ = optimize.fmin(negloglikModel,[1,0],args=(allChoices,[propTotalSum]),full_output = 1)
#  Prop Total & IG
params3,neglllh[2],_,_,_ = optimize.fmin(negloglikModel,[1,0,0],args=(allChoices,[IGOptionsAll,propTotalMax]),full_output = 1)
#  Prop Total & LC
params4,neglllh[3],_,_,_ = optimize.fmin(negloglikModel,[1,0,0],args=(allChoices,[LCOptionsAll,propTotalMax]),full_output = 1)
#  Prop, IG, & LC
params5,neglllh[4],_,_,_ = optimize.fmin(negloglikModel,[1,0,0,0],args=(allChoices,[IGOptionsAll,LCOptionsAll,propTotalMax]),full_output = 1)

varsByComp.iloc[:,0:17].to_csv('varsByComp.csv')  
# Model Comparison using AIC
AICIG = 4 - 2 * -neglllh[0]
AICLCPT = 6 - 2* -neglllh[3]
AICIGPT = 6 - 2* -neglllh[2]

pLCPTBetter =  np.exp((AICLCPT - AICIGPT)/2)

X = [ LCOptionsAll, propTotalcount]
est,llh,_,_,_ = optimize.fmin(negloglikModel,[[0]*len(X)],args=(allChoices,X),full_output = 1)


pchoice = negloglikModel(est.tolist(),allChoices,X,output = 0)
trials['modelLLH'] = 0.0
trials['modelLLH'][trials['trialno']==1] = pchoice

print len(allChoices), len(overlap),len(IGOptionsAll)


 
grouped = varsByComp.groupby('Comparisontype')


#  Get model predictions by comparison
varsByComp['IGOnly'] = [varsByComp['IG'][i] * params[0] for i in range(len(varsByComp['propTotalMax'])) ]

varsByComp['Pred_IG_PT'] = [varsByComp['IG'][i] * params3[1] + varsByComp['propTotalMax'][i] * params3[2] for i in range(len(varsByComp['propTotalMax'])) ]

varsByComp['Pred_LC_PT'] = [varsByComp['LC'][i] * params4[1] + varsByComp['propTotalMax'][i] * params4[2] for i in range(len(varsByComp['propTotalMax'])) ]

varsByComp['Pred_IG_LC_PT'] = [varsByComp['IG'][i] * params5[1] + varsByComp['LC'][i] * params5[2] + varsByComp['propTotalMax'][i] * params5[3] for i in range(len(varsByComp['propTotalMax'])) ]

for c in compNames:
    ind = varsByComp['Comparisontype'] == c
    if sum(ind)!=3:
        pdb.set_trace()
    nodeVals = varsByComp['IGOnly'][ind] 
    varsByComp['IGOnly'][ind] = softMax(nodeVals,nodeVals,1)
    nodeVals = varsByComp['Pred_LC_PT'][ind] 
    varsByComp['Pred_LC_PT'][ind] = softMax(nodeVals,nodeVals,params4[0] )
    nodeVals = varsByComp['Pred_IG_PT'][ind] 
    varsByComp['Pred_IG_PT'][ind] = softMax(nodeVals,nodeVals,params3[0] )
    nodeVals = varsByComp['Pred_IG_LC_PT'][ind] 
    varsByComp['Pred_IG_LC_PT'][ind] = softMax(nodeVals,nodeVals,params5[0] )





#  Plot predictions of model
fig = plt.figure()
for c in compNames:
    ind = varsByComp['Comparisontype'] == c
    preds  = varsByComp['IG'][ind]
    # preds = softMax(preds,preds,1)
    preds  = preds.tolist()
    preds.reverse()
    ax = fig.add_subplot( 3,round(len(compNames)/3.0),compNames.index(c)+1 )
    width = 1
    rects1 = ax.barh(range(len(preds)),preds, height = width-.01,color='black')
    ax.set_title(c)
    ax.set_yticks( range(len(preds)))
    ax.set_xlim(0,1)
plt.show()





#####################################################
###########  Data for Jags in R: ####################
#####################################################


np.savetxt("allChoices.csv", np.array(allChoices), delimiter=",")
test =  [IGOptionsAll[i].values for i in range(len(IGOptionsAll))]
columns = ['N1','N2', 'N3']
IGOptionsDF = pd.DataFrame(test, columns =columns )
IGOptionsDF.to_csv("IGOptionsAll.csv")

LCOptionsDF = pd.DataFrame(LCOptionsAll, columns =columns )
LCOptionsDF.to_csv("LCOptionsAll.csv")

PGOptionsDF = pd.DataFrame(PGOptionsAll, columns =columns )
PGOptionsDF.to_csv("PGOptionsAll.csv")


test =  [propTotalCat[i].values for i in range(len(propTotalCat))]
PTCatOptionsDF = pd.DataFrame(test, columns =columns )
PTCatOptionsDF.to_csv("PTOptionsAllCat.csv")


test =  [propTotalMax[i].values for i in range(len(propTotalMax))]
PTOptionsDF = pd.DataFrame(test, columns =columns )
PTOptionsDF.to_csv("PTOptionsAll.csv")

ind = trials['trialno'] == 1
subjectNo = np.array(trials['subjectno'][ind])
subjectNo.astype(int)
np.savetxt("subjectNo.csv", subjectNo, delimiter=",")


#####################################################
###########  Stuff: #################################
#####################################################

#  Get model predictions
models = ['IG','EC','LC','LS']
modelpreds = []
graphs2 = graphs
for i in range(len(models)):
    modelpreds.append([[0.0] * len(nodeNames1)]*len(comparisons))

for icomp in range(len(comparisons)):
    iprevState = 0
    compgraphs = comparisons[icomp]
    if compgraphs[0] in graphs2:
        nodeNames = nodeNames2
        states = states2
    else:
        nodeNames = nodeNames1
        states = states1

    # Information Gain
    [optimalIntervention,infogainfromOptimal, expInformations, interventions] = optimal_intervention(states,compgraphs,iprevState,nodeNames,discreteVals,likelihoods,priorG)
    ind = np.array(interventions)[:,1] == discreteVals[1]
    # if graphs[0] in graphs2:
    #     ind = ind[:-1]
    IGbyint = np.array(expInformations)[ind]
    modelpreds[0][icomp] = (IGbyint / sum( IGbyint )).tolist()



    # Exp Number of changes
    [x, expChangeNAIVE, expChange,interventions] = mostchange_intervention(states,compgraphs,iprevState,nodeNames,discreteVals,likelihoods,priorG)
    modelpreds[1][icomp]=(np.array(expChange)[ind] / sum(np.array(expChange)[ind])).tolist()


    # Link Comparison 
    [expChildren,expParents,expNeighbors,numDifferentLinks] = count_links(paradigm, compgraphs, discreteVals,nodeNames,causalStrength,states, priorG)
    
    modelpreds[2][icomp] = (np.array(numDifferentLinks) / sum(np.array(numDifferentLinks))).tolist()

    # Perceptual link Similarity
    # linkSims = numDifferentLinks/(expChildren + numDifferentLinks*2)
    # linkSims[np.isnan(linkSims)] = 0
    # modelpreds[3][icomp] = (np.array(linkSims) / sum(np.array(linkSims))).tolist()

    # pdb.set_trace()
f = open('modelpreds.js','w')
f.write( "modelpreds = "+str(json.JSONEncoder().encode(modelpreds)))
f.close()

#######   Correlation with answers at different levels 
rangeN = range(8,29,2)
correlations  = [[],[],[],[]]
difIGLC = np.zeros(shape=(48,len(rangeN)))

for b in rangeN:
    trialdata = trials[(trials['blockno']<b)]
    grouped = trialdata.groupby(['comparisontype','intnode'],sort=True).size()
    grouped =  pd.Series(grouped, dtype='float')
    trialdata.groupby(['comparisontype'],sort=True).size()
    
    for c in trialdata['comparisontype'].unique():
        props = np.array(grouped[c])/float(sum(grouped[c]))
        grouped[c] = props.tolist()
        if c in strcomparisons1:
            nodeNames = nodeNames1
        else:
            nodeNames = nodeNames2
        for n in nodeNames:
            if n not in grouped[c].index:
                grouped= grouped.append(pd.Series(0,index = [[c],[n]]))
    grouped = grouped.sort_index()
    for m in range(len(modelpreds)):
        correlations[m].append(stats.pearsonr(grouped,np.concatenate(modelpreds[m]))[0])
    difIGLC[:,rangeN.index(b)]  = stats.pearsonr(grouped,np.concatenate(modelpreds[0]))[0] - stats.pearsonr(grouped,np.concatenate(modelpreds[2]))[0]



##############################
 
# Write to csv 
def save_data():
    versionname = '5'           
    trials.to_csv('trialdata'+versionname+'.csv')
    blocks.to_csv('blockdata'+versionname+'.csv')
    subjects.to_csv('subjectsdata'+versionname+'.csv')




plt.plot(rangeN,correlations[0],'r')
plt.plot(rangeN,correlations[1],'b')
plt.plot(rangeN,correlations[2],'g')
plt.plot(rangeN,correlations[3],'c')




plt.legend(('IG','EC','LC','LS'),loc = 1 )
plt.xlabel('Blocks Completed')
plt.ylabel('Correlation')
plt.show()


# ##### Get R plottig functions
import rpy2.robjects as robjects
from rpy2.robjects.packages import importr

from rpy2.robjects.vectors import IntVector, FloatVector,StrVector
rprint = robjects.globalenv.get("print")
grdevices = importr('grDevices')
grdevices.png(file="/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data/graphs.png", width=512, height=512)


robjects.r('''
            library(calibrate)
            scatterCor  = function( X, Y, names,datalabels = c()){
                cortext = paste("r = ",as.character(round(cor(X,Y),2)))
                plot(X,Y, xlab = names[1], ylab = names[2])
                dims = par("usr")
                offset = abs(dims[2] - dims[1]) * 0.2
                textxy(dims[2]-offset,min(Y), labs=cortext, cx = 1.2, dcol = "black")

                textxy(X, Y, labs=datalabels, cx = 0.8, dcol = "black", m = c(0, 0))
                abline(lm(Y~X), col="red") 
            }
        ''')

rscatterCor = robjects.globalenv['scatterCor']

#  Get variables to plot

#  Evidence for top node
tableIGPTUncertainty = pd.DataFrame(np.zeros(len(compNames)),index = compNames, columns = ['Uncertainty'])
for c in compNames:
    ind = varsByComp['Comparisontype'] == c
    # tableLCPTUncertainty.loc[c] = -Entropy(varsByComp['Pred_LC_PT'][ind])
    tableIGPTUncertainty.loc[c] = Entropy(varsByComp['Pred_IG_PT'][ind])

tableIGPTUncertainty['numlinks'] = numlinks
tableIGPTUncertainty.to_csv("NodeUncertainty.csv")


varsByComp['IGDifPT'] = np.abs(varsByComp['IG'] -  varsByComp['propTotalMax'])
varsByComp['IGDifPTLC'] = np.abs(varsByComp['IG']  - varsByComp['Pred_LC_PT'])

varsByComp['LCDifPT'] = np.abs(varsByComp['LC'] -  varsByComp['propTotalMax'])

tableIGPTFit = pd.pivot_table(varsByComp, 'IGDifPT', rows =['Comparisontype'])
tableLCPTFit = pd.pivot_table(varsByComp, 'LCDifPT', rows =['Comparisontype'])



# tableIGPTFit = tableIGPTFit.order()
itrials = trials['trialno'] == 1
tableRT = pd.pivot_table(trials[itrials],'rt',rows=['comparisontype'],aggfunc=np.median)

#  Plot in RX = robjects.FloatVector(tableLCPTFit)
tableFit = pd.pivot_table(trials[itrials],'IGllh',rows=['comparisontype'],aggfunc=np.sum)

X = robjects.FloatVector(tableFit)

X = robjects.FloatVector(tableIGPTFit)
X = robjects.FloatVector(tableLCPTFit)
X = com.convert_to_r_matrix(tableLCPTUncertainty)
Y = robjects.FloatVector(tableRT)
datalabels = robjects.StrVector(tableLCPTUncertainty.index)

rscatterCor(X,Y,['Difference: LC and Representativeness','Median RT'],datalabels = datalabels)
 


grouped = trials.groupby('comparisontype')
IGPTllhTable = grouped.sum()[['IGllh','PTllh']]
IGPTllhTable = IGPTllhTable.sort(columns = ['IGllh'])
tab1 =  robjects.FloatVector(IGPTllhTable['IGllh'])
tab2 =  robjects.FloatVector(IGPTllhTable['PTllh'])

robjects.r('''
groupedBar = function(tab1,tab2){
    A = as.matrix(tab1)
    B = as.matrix(tab2)
    mat = rbind(A,B)
    barplot(mat)
    }
    ''')
rgroupedBar = robjects.globalenv['groupedBar']
rgroupedBar(tab1,tab2)
import pandas.rpy.common as com
r_dataframe = com.convert_to_r_dataframe(IGPTllhTable)

robjects.DataFrame(np.array(IGPTllhTable))

plt.scatter(tableRT,tableFit)

tableRT = tableRT.order()
fig = plt.figure()
ind = np.arange(len(tableRT))
width = .35
plt.barh(ind,tableRT)
plt.yticks(ind + width / 2, tableRT.index)
plt.show()


######### Slicing and dicing
# Model predictionsf
varsByComp.pivot(index='Comparisontype', columns='Node', values='propTotalMax').to_csv('varsByComp.csv')  


