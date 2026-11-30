import os
import getpass
import sys

user = getpass.getuser()
sys.path.append("/Users/"+user+"/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")
# sys.path.append("/Users/anna/Desktop/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")
os.chdir("/Users/"+user+"/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")
# os.chdir("/Users/anna/Desktop/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")


import pdb
import numpy as np
from scipy import stats
from scipy import optimize
import pickle
import pandas as  pd
from infogain import *
from random import choice

trials = pd.read_csv("trialdata5.csv")
blocks = pd.read_csv("blockdata5.csv")
subjects = pd.read_csv("subjectsdata5.csv")
numsubjects = max(trials['subjectno'])
varsByComp = pd.read_csv("varsByComp2.csv")



comparisons = [['CC','CE'],['CC','CC1'], ['CC1','CE'], ['CE','CE1'],['CE','Chain'],['CE','ChaintoEnd'],['CE','ChainMidR'], ['CC','Chain'],['CC','ChaintoEnd'],['CC','ChainMidR'], ['Chain','ChaintoEnd'],['Chain','ChainMidR'],['Chain','ChainMidL'], ['Chain','ChainRev'],['Chain','ChainRevEnd'],['CC','OneLink21'], ['CC','OneLink13'], ['CC','OneLink12'], ['CE','OneLink21'], ['CE','OneLink13'], ['CE','OneLink12'], ['Chain','OneLink12'], ['Chain', 'OneLink13'], ['Chain', 'OneLink23'], ['Chain', 'OneLink21'], ['Chain','OneLink31'], ['Chain','OneLink32']]
comparisons.sort()
allgraphs = np.unique(np.array(comparisons)).tolist()
allgraphs.extend(['CE3','CC3'])
allgraphs.sort()
types = [0,0,0,1,1,1,2,2,2,2,2,2,3,3,3,3,3,3]
graphtypes = dict(zip(allgraphs, types))
compNames = [x[0]+' vs. '+x[1] for x in comparisons]
rowNames = []
allCompNames = []
nodeNames = ['N1','N2','N3']
discreteVals = ['#993333','#339999']
paradigm = 'onoff'
causalStrength = .8

for c in compNames:
    rowNames.extend([n + ': ' + c for n in nodeNames])
    allCompNames.extend([c for n in nodeNames])




allChoices = pd.read_csv("AllData.csv")['choices'].tolist()

allChoices = [['N1','N2','N3'].index(node) for node in trials[trials['trialno']==1]['intnode']]

states = getStates(nodeNames,discreteVals)
priorG = [.5,.5]

likelihoods = get_likelihoods(paradigm,allgraphs, nodeNames,discreteVals,states,causalStrength)





# def negloglikByPrior(params,choices,states,compNames,compTypes,allCompNames,allcomparisons,graphtypes,likelihoods,output = 1):
#     temp = params[0]
#     causalStrength = .8
#     priors = params[1:]
#     allgraphs = np.unique(np.array(comparisons)).tolist()
#     likelihoods = get_likelihoods(paradigm,allgraphs, nodeNames,discreteVals,states,causalStrength)

#     if sum(np.array(priors)>0) != len(priors):
#         return 10000
#     predictions = []
#     # compTypes=compTypes.tolist()
#     for ind in range(len(allcomparisons)):
        
#         graphs = allcomparisons[ind]
#         gTypes = [graphtypes[g] for g in graphs]
#         priorG = np.array([priors[t] for t in gTypes])
#         priorG = priorG/sum(priorG)

#         [optimalIntervention,infogainfromOptimal, expInformations, interventions] = optimal_intervention(states,graphs,0,nodeNames,discreteVals,likelihoods,priorG)

#         infogains = np.array(expInformations)[np.array(zip(*interventions)[1]) == discreteVals[1]]
#         predictions.extend(infogains / sum(infogains))
#     predictions = np.array(predictions)
#     options = [np.zeros(3,) for c in range(len(choices))]
#     #  If temperature parameter is included, grab it here and remmove from params otherwise use default

#     # Predictions for all choices
#     pchoice = np.zeros(shape = (len(choices),))
#     for c in range(len(choices)):
#         # graphs = comparisons[compNames.index(compTypes[c])]
#         ipred = np.array(allCompNames) == compTypes[c]
#         preds = predictions[ipred]
#         # pdb.set_trace()
#         pchoice[c]  =  softMax(preds[choices[c]],preds,temp)

#     if output ==1:
#         return - np.sum(np.log(pchoice))
#     else:
#         return np.log(pchoice)


# def negloglikByCausalStrength(params,choices,states,compNames,compTypes,allCompNames,allcomparisons,likelihoods,output = 1):
#     temp = params[0]
#     causalStrength = params[1]
#     priorG = [.5,.5]

#     # priors = params[1:]
#     allgraphs = np.unique(np.array(comparisons)).tolist()
#     likelihoods = get_likelihoods(paradigm,allgraphs, nodeNames,discreteVals,states,causalStrength)

#     predictions = []
#     # compTypes=compTypes.tolist()
#     for ind in range(len(allcomparisons)):
#         graphs = allcomparisons[ind]

#         [optimalIntervention,infogainfromOptimal, expInformations, interventions] = optimal_intervention(states,graphs,0,nodeNames,discreteVals,likelihoods,priorG)

#         infogains = np.array(expInformations)[np.array(zip(*interventions)[1]) == discreteVals[1]]
#         predictions.extend(infogains / sum(infogains))
#     predictions = np.array(predictions)
#     options = [np.zeros(3,) for c in range(len(choices))]
#     #  If temperature parameter is included, grab it here and remmove from paramsotherwise use default
    
#     # Predictions for all choices
#     pchoice = np.zeros(shape = (len(choices),))
#     for c in range(len(choices)):
#         # graphs = comparisons[compNames.index(compTypes[c])]
#         ipred = np.array(allCompNames) == compTypes[c]
#         preds = predictions[ipred]
#         # pdb.set_trace()
#         pchoice[c]  =  softMax(preds[choices[c]],preds,temp)

#     if output ==1:
#         return - np.sum(np.log(pchoice))
#     else:
#         return np.log(pchoice)





# # Testing log likelihood calculations
# test1 = negloglikByCausalStrength([1,.8],allChoices,states,compNames,compTypes,allCompNames,comparisons,likelihoods)
# test2 = negloglikByPrior([1.0,1.0,1.0,1.0,1.0],allChoices,states,compNames,compTypes,allCompNames,comparisons,graphtypes,likelihoods)



# #  Vary Priors
# constraint = lambda priors:  1 if (sum(np.array(priors[1:])>0) == len(priors[1:])) else -1
# priorparams =  optimize.fmin_cobyla(negloglikByPrior,[1.0,1.0,1.0,1.0,1.0],cons = constraint,consargs = [],args = [allChoices,states,compNames,compTypes,allCompNames,comparisons,graphtypes,likelihoods])

# llh = negloglikByPrior(priorparams,allChoices,states,compNames,compTypes,allCompNames,comparisons,graphtypes,likelihoods)
# BIC = -2*-llh+1*np.log(105*27)






def multiNomLik(X,P):
    X = np.array(X)
    P = np.array(P)

    loglik = np.log(np.float(math.factorial(sum(X)))/np.product([math.factorial(x) for x in X])) + np.sum([np.log(P[i]**X[i]) for i in range(len(X))])
    return loglik



def multinomLLHCombined( params,comparisons,varsByComp,likelihoods,states,nodeNames,discreteVals,models,outputPreds = False):
    temp = params[0]
    theta = params[1]
    causalStrength = .8
    priorG = [.5,.5]
    pOutcome = 0
    predictions = []
    print params
    if temp<0:
        return 10000
    for comp in comparisons:
        ind = varsByComp['Comparisontype'] == comp[0]+ " vs. "+comp[1]
        observed = varsByComp[ind]['data']

        IG = np.array(varsByComp[ind][models[0]])
        PTS = np.array(varsByComp[ind][models[1]])
        weightedSum = theta*IG+(1-theta)*PTS
        # print weightedSum
        pPred = np.exp(weightedSum/temp) / np.sum(np.exp(weightedSum/temp))
        predictions.extend(pPred.tolist())
        # print observed,pPred
        pOutcome = pOutcome + multiNomLik(observed,pPred)
    # print params,pOutcome
    
    if np.isfinite(pOutcome):
        if outputPreds:
            return -pOutcome, predictions
        else:
            print pOutcome
            return -pOutcome
    else: 
        print pOutcome
        return 10000


currentModels = ['IG','propTotalMax']
[temp,theta] =  optimize.fmin_cobyla(multinomLLHCombined,[1,.5],cons = [],consargs = [],args = [comparisons,varsByComp,likelihoods,states,nodeNames,discreteVals,currentModels])
[llh,preds] = multinomLLHCombined([temp,theta],comparisons,varsByComp,likelihoods,states,nodeNames,discreteVals,currentModels,outputPreds = True)
print "likelihood -"+ str(llh)
BIC = (-2)*(-llh)+2*np.log(105*27)
print 'BIC '+ str(BIC)
corr = np.corrcoef(preds,varsByComp['data'])[0][1]**2
print 'rsquare ' + str(corr)


# Correlation of predictions from IG and PG
np.corrcoef(varsByComp['PG'],varsByComp['IG'])[0][1]


def multinomLLHSimple( params,comparisons,varsByComp,likelihoods,states,nodeNames,discreteVals,model,outputPreds = False):
    temp = params[0]
    causalStrength = .8
    priorG = [.5,.5]
    pOutcome = 0
    predictions = []
    if temp<0:
        return 10000
    for comp in comparisons:
        ind = varsByComp['Comparisontype'] == comp[0]+ " vs. "+comp[1]
        observed = varsByComp[ind]['data']

        IG = varsByComp[ind][model]
        pPred = np.exp(IG/temp) / np.sum(np.exp(IG/temp))
        predictions.extend(pPred.tolist())
        # print observed,pPred
        pOutcome = pOutcome + multiNomLik(observed,pPred)
    # print params,pOutcome
    
    if np.isfinite(pOutcome):
        if outputPreds:
            return -pOutcome, predictions
        else:
            print pOutcome
            return -pOutcome
    else: 
        print pOutcome
        return 10000



multinomLLHSimple([0.37],comparisons,varsByComp,likelihoods,states,nodeNames,discreteVals,'IG')
constraint = lambda params:  1 if (sum(np.array(params)>0.01) == len(params)) else -1

currentModel = 'LC'
temp =  optimize.fmin_cobyla(multinomLLHSimple,[1],cons = [],consargs = [],args = [comparisons,varsByComp,likelihoods,states,nodeNames,discreteVals,currentModel])

[llh,preds] = multinomLLHSimple([temp],comparisons,varsByComp,likelihoods,states,nodeNames,discreteVals,currentModel,outputPreds = True)
print "likelihood -"+ str(llh)
BIC = (-2)*(-llh)+1*np.log(105*27)
print 'BIC '+ str(BIC)
corr = np.corrcoef(preds,varsByComp['data'])[0][1]**2
print 'rsquare ' + str(corr)



#############################################################################
########################## Fit with priors for graphs #########################
#############################################################################


def multinomLLHP( params,comparisons,varsByComp,likelihoods,states,nodeNames,discreteVals,graphtypes,output=0):
    temp = params[0]
    causalStrength = .8
    priors = params[1:]
    pOutcome = 0
    predictions = []
    if sum(np.array(priors)>0) != len(priors):
        return 10000
    for comp in comparisons:
        ind = varsByComp['Comparisontype'] == comp[0]+ " vs. "+comp[1]
        observed = varsByComp[ind]['data']

        gTypes = [graphtypes[g] for g in comp]
        priorG = np.array([priors[t] for t in gTypes])
        priorG = priorG/np.sum(priorG)

        [optimalIntervention,infogainfromOptimal, expInformations, interventions] = optimal_intervention(states,comp,0,nodeNames,discreteVals,likelihoods,priorG)
        # print expInformations
        infogains = np.array(expInformations)[np.array(zip(*interventions)[1]) == discreteVals[1]]
        IG = infogains / sum(infogains)
        pPred = np.exp(IG/temp) / np.sum(np.exp(IG/temp))
        predictions.extend(pPred)
        # print observed,pPred
        pOutcome = pOutcome + multiNomLik(observed,pPred)
    # print params,pOutcome
    
    if not np.isfinite(pOutcome):
        print pOutcome
        return 10000
    elif output==1:
        return -pOutcome, predictions
    else:
        print pOutcome
        return -pOutcome

multinomLLHP( [ 0.3,  0.25,  .25,  .25,  .25],comparisons,varsByComp,likelihoods,states,nodeNames,discreteVals,graphtypes)
constraint = lambda params:  1 if (sum(np.array(params)>0.01) == len(params)) else -1
priorparams =  optimize.fmin_cobyla(multinomLLHP,[1.0,1.0,1.0,1.0,1.0],cons = [],consargs = [],args = [comparisons,varsByComp,likelihoods,states,nodeNames,discreteVals,graphtypes])
[llh,preds] = multinomLLHP( priorparams,comparisons,varsByComp,likelihoods,states,nodeNames,discreteVals,graphtypes,output=1)

np.corrcoef(preds,varsByComp['data'])[0][1]**2

thisGrid = np.empty(shape=(10,10))
for priorCC in range(10):
    for priorOL in range(10):
        llh = multinomLLHP( [ 0.38444215,  (priorCC/10.0)+.01,  .5,  .5,  (priorOL/10.0)+.01],comparisons,varsByComp,likelihoods,states,nodeNames,discreteVals,graphtypes)
        thisGrid[priorCC][priorOL] = llh

plt.pcolor(thisGrid)
plt.colorbar()
plt.ylabel("Likelihood Common Cause")
plt.xlabel("Likelihood One-Link")
plt.show()



#############################################################################
########################## Fit with causal strength #########################
#############################################################################


def multinomLLHP( params,comparisons,varsByComp,states,paradigm,nodeNames,discreteVals,graphs,output = 0):
    temp = params[0]
    causalStrength = params[1]
    priorG = [.5,.5]
    pOutcome = 0
    predictions = []
    likelihoods = get_likelihoods(paradigm,graphs, nodeNames,discreteVals,states,causalStrength)
    if (sum(np.array(params)>0) != len(params)) or causalStrength>1:
        return 10000
    for comp in comparisons:
        ind = varsByComp['Comparisontype'] == comp[0]+ " vs. "+comp[1]
        observed = varsByComp[ind]['data']

        [optimalIntervention,infogainfromOptimal, expInformations, interventions] = optimal_intervention(states,comp,0,nodeNames,discreteVals,likelihoods,priorG)
        # print expInformations
        infogains = np.array(expInformations)[np.array(zip(*interventions)[1]) == discreteVals[1]]
        IG = infogains / sum(infogains)
        pPred = np.exp(IG/temp) / np.sum(np.exp(IG/temp))
        predictions.extend(pPred)
        # print observed,pPred
        pOutcome = pOutcome + multiNomLik(observed,pPred)
    # print params,pOutcome
    print params
    if output == 1:
        print pOutcome
        return -pOutcome, predictions
    else:
        return -pOutcome



multinomLLHP([1,.8],comparisons,varsByComp,states,paradigm,nodeNames,discreteVals,allgraphs)
constraint1 = lambda params:  1 if (sum(np.array(params)>0.01) == len(params)) else -1
constraint2 = lambda params:  1 if params[1]<1 else -1

CSparams =  optimize.fmin_cobyla(multinomLLHP,[1,.8],cons = [constraint1,constraint2],consargs = [],args = [comparisons,varsByComp,states,paradigm,nodeNames,discreteVals,allgraphs])

[__,preds] = multinomLLHP(CSparams,comparisons,varsByComp,states,paradigm,nodeNames,discreteVals,allgraphs,output = 1)
np.corrcoef(preds,varsByComp['data'])[0][1]**2

