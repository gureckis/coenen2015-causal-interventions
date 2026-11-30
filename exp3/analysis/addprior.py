import sys
sys.path.append("/Users/gureckisadmin/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")
import os
os.chdir("/Users/gureckisadmin/Dropbox/NYU/ActiveCausalLearning - GIT/exp5/Data")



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


trials = pd.read_csv('trials.csv')


discreteVals = ["#993333","#339999"]
nodeNames = ['N1','N2','N3']
causalStrength = 0.8
paradigm ='onoff'
states = getStates(nodeNames, discreteVals)
graphs =  ['CC','CC1','CE','CE1','Chain','ChainMidL','ChainMidR','ChainRev','ChainRevEnd','ChaintoEnd','OneLink12','OneLink13','OneLink21','OneLink23','OneLink31','OneLink32']
likelihoods = get_likelihoods(paradigm,graphs, nodeNames,discreteVals,states,causalStrength)


# # Add infogain statistics to trials 
# trials['comparisontype'] = ''
# trials['infogain'] = 0.0
trials['newprior'] = 0.0
# trials['expinfogain'] = 0.0
# trials['maxinfogain'] = 0.0
# trials['infogainNAIVE'] = 0.0
# trials['expinfogainNAIVE'] = 0.0
# trials['optimalintnode'] = ''
# trials['optimalintstate'] = ''
# trials['iprevState'] = 0
# trials['icurrentState'] = 0

# if 5 in version:
#     trials['group'] = 0


intnames = []
for n in range(len(nodeNames)):
    for i in range(len(discreteVals)):
        intname = nodeNames[n] + discreteVals[i]
        intnames.append(intname)
        trials[intname] = 0.0


for i in range(len(trials)):
    # if (trials['graph'][i] in graphs2):
    #     threenodes = 1
    #     nodeNames = nodeNames2
    #     states = states2
    alloff = [discreteVals[0]]*3
    # else:
    #     threenodes = 0
    #     nodeNames = nodeNames1
    #     states = states1
    #     alloff = [discreteVals[0]]*4

    comptype = sorted([trials['hyp1'][i],trials['hyp2'][i]])
    trials['comparisontype'][i] = comptype[0]+' vs. '+comptype[1]



    intnode = trials['intnode'][i]
    intcolor = trials['intervention'][i]
    graphs = [trials['hyp1'][i], trials['hyp2'][i]]
    # likelihoods = get_likelihoods(paradigm,graphs, nodeNames,discreteVals,states,causalStrength)

    # if (trials['trialno'][i] == 1) | (trials['cond'][i] != 'temporal'): # In the first trial or non-temporal condition
    state = alloff # Previous state was all red
    # else:
    #     if threenodes == 1:
    #         state = trials.ix[i-1,['newn1','newn2','newn3']] # previous state is new state from previous trial
    #     else:
    #         state = trials.ix[i-1,['newn1','newn2','newn3','newn4']] # previous state is new state from previous trial

    if (trials['trialno'][i] ==  1): # In first trial of this block
        priorG = [1.0/len( graphs )]*len( graphs ) #  equal priors
    else:
        # Otherwise prior has changed
        priorFirst = trials['newprior'][i-1]
        priorG = [priorFirst,1-priorFirst] 


    fullstate = dict.fromkeys(states[0])
    newstate = dict.fromkeys(states[0])
    ind = 0
    for n in nodeNames: 
        fullstate[n] = state[ind]
        newstate[n] =  trials.ix[i,['newn1','newn2','newn3','newn4']][ind]
        ind += 1
    iprevState = states.index( fullstate )
    icurrentState = states.index( newstate )
    # trials['iprevState'] = iprevState
    # trials['icurrentState'] = icurrentState

    if priorG == [1,0]:
        priorG  = [0.99,01]
    elif priorG == [0,1]:
        priorG = [0.01,0.99]

    # Get expected and real information gain stats from this trials 
    infogainstats = information_gain(states,graphs,iprevState, icurrentState, intnode, intcolor,likelihoods, priorG)
    # trials['expinfogain'][i] = infogainstats[0]
    # trials['infogain'][i] = infogainstats[1]
    trials['newprior'][i] = infogainstats[2][0]

trials.to_csv("trials.csv")
