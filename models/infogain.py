from bayesnet import *
import sys
import random
import math
import pdb
from itertools import chain
import json
from random import choice
import numpy as np
import copy


def build_graph(paradigm, discreteVals,type,nodeNames,p,previousState,intervention):
    if type== 'Null': # Null Model (no links)
        allParents = {nodeNames[0]:[], nodeNames[1]:[],nodeNames[2]:[]}
    if type== 'Chain':# A->B->C
        allParents = {nodeNames[0]:[], nodeNames[1]:[nodeNames[0]],nodeNames[2]:[nodeNames[1]]}
    if type== 'ChaintoEnd': # A->C->B
        allParents = {nodeNames[0]:[], nodeNames[1]:[nodeNames[2]],nodeNames[2]:[nodeNames[0]]}
    if type== 'ChainMidR': # B->C->A
        allParents = {nodeNames[0]:[nodeNames[2]], nodeNames[1]:[],nodeNames[2]:[nodeNames[1]]}
    if type== 'ChainMidL': # B->A->C
        allParents = {nodeNames[0]:[nodeNames[1]], nodeNames[1]:[],nodeNames[2]:[nodeNames[0]]}
    elif type== 'ChainRev': # A<-B<-C
        allParents = {nodeNames[0]:[nodeNames[1]],nodeNames[1]: [nodeNames[2]],nodeNames[2]:[]}
    elif type== 'ChainRevEnd': # B<-A<-C
        allParents = {nodeNames[0]:[nodeNames[2]],nodeNames[1]: [nodeNames[0]],nodeNames[2]:[]}
    elif type == 'CC': #B->A/C
        allParents = {nodeNames[0]:[nodeNames[1]],nodeNames[1]: [],nodeNames[2]:[nodeNames[1]]}
    elif type == 'CC1': #A->B/C
        allParents = {nodeNames[0]:[],nodeNames[1]: [nodeNames[0]],nodeNames[2]:[nodeNames[0]]}
    elif type == 'CC3': #C->A/B
        allParents = {nodeNames[0]:[nodeNames[2]],nodeNames[1]: [nodeNames[2]],nodeNames[2]:[]}
    elif type == 'CE': # A->B<-C
        allParents = {nodeNames[0]:[],nodeNames[1]: [nodeNames[0],nodeNames[2]], nodeNames[2]:[]}
    elif type == 'CE1': # B->A<-C
        allParents = {nodeNames[0]:[nodeNames[1],nodeNames[2]],nodeNames[1]: [], nodeNames[2]:[]}
    elif type == 'CE3': # A->C<-B
        allParents = {nodeNames[0]:[],nodeNames[1]: [], nodeNames[2]:[nodeNames[0],nodeNames[1]]}
    elif type== 'OneLink12':# A -> B
        allParents = {nodeNames[0]:[],nodeNames[1]: [nodeNames[0]],nodeNames[2]:[]}
    elif type== 'OneLink13':# A ->C
        allParents = {nodeNames[0]:[],nodeNames[1]: [],nodeNames[2]:[nodeNames[0]]}
    elif type== 'OneLink23':# B -> C
        allParents = {nodeNames[0]:[],nodeNames[1]: [],nodeNames[2]:[nodeNames[1]]}
    elif type== 'OneLink21':# B -> A
        allParents = {nodeNames[0]:[nodeNames[1]],nodeNames[1]: [],nodeNames[2]:[]}
    elif type== 'OneLink31':# C -> A
        allParents = {nodeNames[0]:[nodeNames[2]],nodeNames[1]: [],nodeNames[2]:[]}
    elif type== 'OneLink32':# C -> B
        allParents = {nodeNames[0]:[],nodeNames[1]: [nodeNames[2]],nodeNames[2]:[]}
    elif type == 'Diamond':
        allParents = {nodeNames[0]: [], nodeNames[1]: [nodeNames[0]],nodeNames[2]: [nodeNames[0]],nodeNames[3]: [nodeNames[1],nodeNames[2]]}
    elif type == 'DiamondCE':
        allParents = {nodeNames[0]: [], nodeNames[1]: [nodeNames[0],nodeNames[3]],nodeNames[2]: [nodeNames[0],nodeNames[3]],nodeNames[3]: []}
    elif type == 'DiamondReverse':
        allParents = {nodeNames[0]: [nodeNames[1],nodeNames[2]], nodeNames[1]: [nodeNames[3]],nodeNames[2]: [nodeNames[3]],nodeNames[3]: []}
    elif type == 'DiamondBottomChain':
        allParents = {nodeNames[0]: [], nodeNames[1]: [nodeNames[0], nodeNames[3]],nodeNames[2]: [nodeNames[0]],nodeNames[3]: [nodeNames[2]]}
    elif type == 'DiamondCircle1':
        allParents = {nodeNames[0]: [], nodeNames[1]: [nodeNames[2],nodeNames[3]],nodeNames[2]: [nodeNames[0],nodeNames[3]],nodeNames[3]:[]}
    elif type == 'DiamondCircle2':
        allParents = {nodeNames[0]: [], nodeNames[1]: [nodeNames[0]],nodeNames[2]: [nodeNames[1]],nodeNames[3]: [nodeNames[1],nodeNames[2]]}
    elif type == 'LinktoCC':
        allParents = {nodeNames[0]: [], nodeNames[1]: [nodeNames[0]],nodeNames[2]: [nodeNames[1]],nodeNames[3]: [nodeNames[1]]}
    elif type == 'LinktoChain':
        allParents = {nodeNames[0]: [], nodeNames[1]: [nodeNames[0]],nodeNames[2]: [nodeNames[1]],nodeNames[3]: [nodeNames[2]]}
    elif type == 'LinktoChain2':
        allParents = {nodeNames[0]: [], nodeNames[1]: [nodeNames[0]],nodeNames[2]: [nodeNames[3]],nodeNames[3]: [nodeNames[1]]}
    elif type == 'CC4Nodes':
        allParents = {nodeNames[0]: [], nodeNames[1]: [nodeNames[0]],nodeNames[2]: [nodeNames[0]],nodeNames[3]: [nodeNames[0]]}
    elif type == 'Chain4':
        allParents = {nodeNames[0]: [], nodeNames[1]: [nodeNames[0]],nodeNames[2]: [nodeNames[1]],nodeNames[3]: [nodeNames[2]]}
    elif type == 'RevChain4':
        allParents = {nodeNames[0]: [nodeNames[1]], nodeNames[1]: [nodeNames[2]],nodeNames[2]: [nodeNames[3]],nodeNames[3]: []}
    elif type == 'DiamondNWReverse':
        allParents = {nodeNames[0]: [nodeNames[1]], nodeNames[1]: [],nodeNames[2]: [nodeNames[0]],nodeNames[3]: [nodeNames[2]]}
    elif type == 'LinktoCCRev':
        allParents = {nodeNames[0]: [], nodeNames[1]: [nodeNames[2]],nodeNames[2]: [nodeNames[0]],nodeNames[3]: [nodeNames[2]]}
    elif type == 'CCChainMix':
        allParents = {nodeNames[0]: [], nodeNames[1]: [nodeNames[0]],nodeNames[2]: [nodeNames[1]],nodeNames[3]: [nodeNames[0]]}
    elif type == 'ChainEndNode':
        allParents = {nodeNames[0]: [], nodeNames[1]: [nodeNames[0]],nodeNames[2]: [nodeNames[1]],nodeNames[3]: []}
    elif type == 'LinktoCE':
        allParents = {nodeNames[0]: [], nodeNames[1]: [nodeNames[0]],nodeNames[2]: [nodeNames[1],nodeNames[3]],nodeNames[3]: []}
    elif type == 'CC4': 
        allParents = {nodeNames[0]:[],nodeNames[1]: [nodeNames[0]],nodeNames[2]:[nodeNames[0]],nodeNames[3]:[nodeNames[0]]}
    elif type == 'FourOneLink43': #
        allParents = {nodeNames[0]:[],nodeNames[1]: [],nodeNames[2]:[nodeNames[3]],nodeNames[3]:[]}
    elif type == 'FourOneLink42': #
        allParents = {nodeNames[0]:[],nodeNames[1]: [nodeNames[3]],nodeNames[2]:[],nodeNames[3]:[]}
    elif type == 'LinktoChain2First':
        allParents = {nodeNames[0]: [], nodeNames[1]: [nodeNames[2]],nodeNames[2]: [nodeNames[0]],nodeNames[3]: [nodeNames[1]]}
    elif type == 'LinktomidChain2First':
        allParents = {nodeNames[0]: [], nodeNames[1]: [nodeNames[2]],nodeNames[2]: [nodeNames[0],nodeNames[3]],nodeNames[3]: []}
    elif type == 'CC4Rev':
        allParents = {nodeNames[0]: [nodeNames[3]], nodeNames[1]: [nodeNames[3]],nodeNames[2]: [nodeNames[3]],nodeNames[3]: []}
    elif type == 'LinktoCCRev2':
        allParents = {nodeNames[0]: [nodeNames[2]], nodeNames[1]: [nodeNames[2]],nodeNames[2]: [nodeNames[3]],nodeNames[3]: []}
    elif type == 'CCtoLink': 
        allParents = {nodeNames[0]:[],nodeNames[1]: [nodeNames[0]],nodeNames[2]:[nodeNames[0]],nodeNames[3]:[nodeNames[2]]}
    elif type == 'CCtoLinkRev':
        allParents = {nodeNames[0]: [nodeNames[1]], nodeNames[1]: [nodeNames[3]],nodeNames[2]: [nodeNames[3]],nodeNames[3]: []}
    elif type == 'TwoCC4':
        allParents = {nodeNames[0]: [], nodeNames[1]: [nodeNames[0]],nodeNames[2]: [nodeNames[0]],nodeNames[3]: []}
    elif type == 'TwoCC4Rev':
        allParents = {nodeNames[0]: [nodeNames[3]], nodeNames[1]: [],nodeNames[2]: [nodeNames[3]],nodeNames[3]: []}
    bayesNodes = range(len(nodeNames))
    for n in range(len(nodeNames)):
        # pdb.set_trace()
        if len(allParents[nodeNames[n]]) == 0: # No parents
            if nodeNames[n] in intervention: # Intervention happened
                newState = intervention[nodeNames[n]]
                val1 = 1.0 if newState==discreteVals[0] else 0.0    
            else: # No intervention happened
                val1 = 1.0 if previousState[nodeNames[n]]==discreteVals[0] else 0.0            
            cpt = [val1,(1.0-val1)]     
        elif len(allParents[nodeNames[n]]) == 1: # One parent
            if nodeNames[n] in intervention: # Intervention happened
                allParents[nodeNames[n]] = []# graph surgery
                newState = intervention[nodeNames[n]]
                val1 = 1.0 if newState == discreteVals[0] else 0.0
                cpt = [val1,(1.0-val1)]
            else: # No intervention happened
                val1 = 1.0 if previousState[nodeNames[n]]==discreteVals[0] else 0.0 
                cpt = {(discreteVals[0],): [val1*1+(1-val1)*p, val1*0+(1-val1)*(1-p)], 
                (discreteVals[1],): [(1-val1)*0+val1*(1-p), (1-val1)*1+val1*p]}
        elif len(allParents[nodeNames[n]]) == 2: # Two parents
            if nodeNames[n] in intervention: # Intervention happened
                allParents[nodeNames[n]] = [] # graph surgery
                newState = intervention[nodeNames[n]]
                val1 = 1.0 if newState == discreteVals[0] else 0.0
                cpt = [val1,(1-val1)]
            else: # No intervention happened
                if paradigm == 'hilo':
                    val1 = 1.0 if previousState[nodeNames[n]]==discreteVals[0] else 0.0 
                    cpt = {(discreteVals[0],discreteVals[0]): [val1*1.0 + (1.0-val1)*(1.0-((1.0-p)**2.0)),val1*0+(1.0-val1)*((1.0-p)**2)], 
                    (discreteVals[1],discreteVals[0]): [val1*(1.0-p)**2.0+0.5*p**2.0+(p*(1-p)), (1.0-val1)*(1.0-p)**2.0+0.5*p**2.0+(p*(1-p))],
                    (discreteVals[0],discreteVals[1]): [val1*(1.0-p)**2+0.5*p**2.0+(p*(1-p)), (1.0-val1)*(1.0-p)**2.0+0.5*p**2.0+(p*(1-p))],
                    (discreteVals[1],discreteVals[1]): [val1*((1.0-p)**2.0) +(1.0-val1)*0.0, val1*(1.0-((1.0-p)**2.0)) + (1.0-val1)*1.0]}
                elif paradigm == 'onoff':
                    val1 = 1.0 if previousState[nodeNames[n]]==discreteVals[0] else 0.0 
                    cpt = {(discreteVals[0],discreteVals[0]): [val1*1.0 + (1.0-val1)*0.0,val1*0.0+(1.0-val1)*1.0], 
                    (discreteVals[1],discreteVals[0]): [val1*(1.0-p)+(1.0-val1)*0.0, val1*p + (1.0-val1)*1.0],
                    (discreteVals[0],discreteVals[1]): [val1*(1.0-p)+(1.0-val1)*0.0, val1*p + (1.0-val1)*1.0],
                    (discreteVals[1],discreteVals[1]): [val1*((1.0-p)**2.0)+(1.0-val1)*0.0,val1*(p+((1.0-p)*p)) + (1.0-val1)*1.0]}
        thisNode = DiscreteBayesNode(nodeNames[n],allParents[nodeNames[n]],DiscreteCPT(discreteVals,cpt)) # Define node
        thisNode = DiscreteBayesNode(nodeNames[n],allParents[nodeNames[n]],DiscreteCPT(discreteVals,cpt)) # Define node
        bayesNodes[n] = thisNode    
    graph = DiscreteBayesNet(bayesNodes)
    return (graph, allParents)
    

 

def state_likelihoods(paradigm, discreteVals,type,nodeNames,causalStrength,previousState,intervention,states):
    # get likelihood of new states given current states and intervention
    bayesNet = build_graph(paradigm, discreteVals, type, nodeNames, causalStrength, previousState,intervention)
    graph = bayesNet[0]
    allParents = bayesNet[1]
    stateProbs = [0]*len(states)
    ind = 0
    for s in states:
        if intervention.items() in s.items(): # state does not include intervention
            stateProb = 0.0
        else: 
            stateProb = 1.00 # initialise probability of this state               
            for n in nodeNames:
                if allParents[n] == []: # n has no parents
                    prob = graph.enumerate_ask(n,intervention) # get prior
                    stateProb = stateProb * prob[s[n]] # multiply by prior
                else:
                    stateProb = stateProb * parent_probs(graph,n,s,allParents)  # multiply by prob given its parents
        stateProbs[ind] = stateProb
        ind = ind+1
    return stateProbs
        

def parent_probs(graph, node,state,allParents):
    # get probability of node given state of its parents
    parentStates = [0]*len(allParents[node])
    for p in range(len(allParents[node])): parentStates[p] = state[allParents[node][p]] # parents' state    
    allProbs = graph.variables[node].cpt.prob_dist(parentStates) # get node's state given parents 
    stateProb = allProbs[state[node]] # get probability for node given this state & parents
    return stateProb 
    


def get_likelihoods(paradigm,graphs, nodeNames,discreteVals,states,causalStrength):
    # get likelihoods of observations for all graphs and interventions
    likelihoods = dict.fromkeys(graphs)
    for g in graphs:
        likelihoods[g] = dict.fromkeys(nodeNames)
        for n in nodeNames: # intervened node
            likelihoods[g][n] = dict.fromkeys(discreteVals)
            for i in discreteVals: # value of intervention
                intervention = {n:i}
                likelihoods[g][n][i] = [[0]*len(states)]*len(states)
                for s in range(len(states)): # previous states    
                        llH = state_likelihoods(paradigm, discreteVals,g,nodeNames,causalStrength,states[s],intervention,states)
                        likelihoods[g][n][i][s] = llH
                        # if sum(likelihoods[g][n][i][s]) != 1.0:
                            # print sum(likelihoods[g][n][i][s])
                            # print g, 'probabilities do not sum to 1'
    return likelihoods



def get_yprob(state, likelihoods,iprevState,intNode, intType,priorG,graphs):
    yProb = [0]*len(likelihoods.keys())
    for g in graphs: 
        indG = graphs.index(g)
        yProb[indG] =  likelihoods[g][intNode][intType][iprevState][state]*priorG[indG]        
    return sum(yProb)





# Information gain (expected and actual) of specific intervention given specific previous state
def information_gain(states,graphs,iprevState,inewState,intNode, intType,likelihoods, priorG):
    if len(likelihoods) == 2:
        adjlikelihoods = likelihoods[1]
        likelihoods = likelihoods[0]
    else:
        adjlikelihoods = likelihoods

    # Uncertainty BEFORE making the interventionn
    prevUncertainty = 0.0
    for g in range(len(graphs)):
        if priorG[g]>0.0:
            prevUncertainty -= priorG[g] * math.log(priorG[g],2)


    expUncertainty = 0.0
    newUncertainty = 0.0
    newPrior = [0.0]*len(priorG)
    individualLLH = [0.0]*len(priorG)
    for y in range(len(states)):
        pyGivenA = get_yprob(y,likelihoods,iprevState,intNode, intType,priorG,graphs)
        # If Observing Y is possible at all given previous state
        if pyGivenA != 0.0:
            for g in graphs:
                indg=+1
                prior = priorG[graphs.index(g)]
                pyGivenGADecision = adjlikelihoods[g][intNode][intType][iprevState][y]
                pyGivenGALearning = likelihoods[g][intNode][intType][iprevState][y]


                # If observing y is possible at all given previous state and this graph
                if (pyGivenGADecision != 0.0) & (prior !=0):
                    pgGivenAY = pyGivenGALearning* prior/pyGivenA

                    # 
                    # Add uncertainty 
                    try:
                        expUncertainty = expUncertainty - pyGivenGADecision * prior * math.log(pgGivenAY,2)
                    except:
                        pdb.set_trace()

                    # Actual information gain from this particular outcome
                    if y == inewState:
                        newUncertainty = newUncertainty - pgGivenAY  * math.log(pgGivenAY,2)
                        ind = graphs.index(g)
                        newPrior[ind] = pgGivenAY
                        individualLLH[ind] = pyGivenGADecision
                        # if newPrior[0] == 0.5:
                        #     pdb.set_trace()
        elif y==inewState:
            newUncertainty = prevUncertainty
    

    # Expected and atual reduction in uncertainty (Information Gain)
    expinfogain = prevUncertainty - expUncertainty
    actInfogain = prevUncertainty - newUncertainty
    return expinfogain, actInfogain, newPrior,individualLLH


# Information gain (expected and actual) of specific intervention given specific previous state
def probability_gain(states,graphs,iprevState,inewState,intNode, intType,likelihoods, priorG):
    if len(likelihoods) == 2:
        adjlikelihoods = likelihoods[1]
        likelihoods = likelihoods[0]
    else:
        adjlikelihoods = likelihoods

    
    newPrior = [0.0]*len(priorG)
    individualLLH = [0.0]*len(priorG)
    expProbGain = 0.0
    for y in range(len(states)):
        pyGivenA = get_yprob(y,likelihoods,iprevState,intNode, intType,priorG,graphs)
        g_posteriors = np.zeros(shape = len(graphs))
        if pyGivenA != 0.0:
            for g in graphs:
                indg = graphs.index(g)
                prior = priorG[indg]

                pyGivenGADecision = adjlikelihoods[g][intNode][intType][iprevState][y]
                pyGivenGALearning = likelihoods[g][intNode][intType][iprevState][y]

                # If observing y is possible at all given previous state and this graph
                if (pyGivenGADecision != 0.0) & (prior !=0):
                    pgGivenAY = pyGivenGALearning* prior/pyGivenA

                    g_posteriors[indg] = pgGivenAY
                    # print  g_posteriors[indg]
                    
                    # # Add uncertainty 
                    # try:
                    #     expUncertainty = expUncertainty - pyGivenGADecision * prior * math.log(pgGivenAY,2)
                    # except:
                    #     pdb.set_trace()

                    # Actual propability gain from this particular outcome
                    # if y == inewState:
                    #     newUncertainty = newUncertainty - pgGivenAY  * math.log(pgGivenAY,2)
                    #     ind = graphs.index(g)
                    #     newPrior[ind] = pgGivenAY
                    #     individualLLH[ind] = pyGivenGADecision
                        # if newPrior[0] == 0.5:
                        #     pdb.set_trace()
            expProbGain = expProbGain + pyGivenA * np.max(g_posteriors)
    # expProbGain = np.max(g_posteriors) -  np.max(priorG)
    # print np.max(g_posteriors), np.max(priorG),priorG
    expProbGain = expProbGain - np.max(priorG)
    return expProbGain, '', '',''


#  Number of expected changes from intervention state
def exp_changes(states,graphs,iprevState,inewState,intNode, intType,likelihoods, priorG):
    expchanges = 0.0
    expchangesNAIVE = 0.0
    allChanges = []
    expchangesAll = [0] * len(graphs)
    for change in range(len(graphs)):
        allChanges.append([])

    for y in range(len(states)):
        pyGivenA = get_yprob(y,likelihoods,iprevState,intNode, intType,priorG,graphs)
        # If Observing Y is possible at all given previous state
        if pyGivenA != 0.0:
            for g in graphs:
                indg=+1
                prior = priorG[graphs.index(g)]
                pyGivenGA = likelihoods[g][intNode][intType][iprevState][y]
                
                # If observing y is possible at all given previous state and this graph
                if (pyGivenGA != 0.0) & (prior !=0):
                    # Expected number of changes from this observation
                    numChanges = sum(np.array(states[iprevState].values()) != np.array(states[y].values()))
                    if states[iprevState][intNode] != intType:
                        numChanges = numChanges - 1
                    # Add changes to overall expected, weighted by prior and probability of observation given graph
                    expchanges = expchanges + prior * pyGivenGA * numChanges
                    expchangesAll[graphs.index(g)] += pyGivenGA * numChanges

                    if not (intNode in allChanges[graphs.index(g)]):
                        allChanges[graphs.index(g)].append(intNode)
                        expchangesNAIVE =+ 1 * prior

    return expchanges, expchangesNAIVE, expchangesAll





def possible_infogain(states,graphs,iprevState,nodeNames,discreteVals,likelihoods,priorG):
    expinfogains = []
    for n in range(len(nodeNames)):
        for i in range(len(discreteVals)):
            expinfogains.append(information_gain(states,graphs,iprevState,[],nodeNames[n],discreteVals[i],likelihoods,priorG)[0]) 
    return expinfogains 

def possible_probgain(states,graphs,iprevState,nodeNames,discreteVals,likelihoods,priorG):
    expinfogains = []
    for n in range(len(nodeNames)):
        for i in range(len(discreteVals)):
            expinfogains.append(probability_gain(states,graphs,iprevState,[],nodeNames[n],discreteVals[i],likelihoods,priorG)[0]) 
    return expinfogains 


#  For a given state outputs optimal Intervention & exp infogain, as well as expected infogain from all interventions
def optimal_intervention(states,graphs,iprevState,nodeNames,discreteVals,likelihoods,priorG):
    interventions = []
    expinfogains = []
    for n in range(len(nodeNames)):
        for i in range(len(discreteVals)):
            interventions.append([nodeNames[n],discreteVals[i]])
            expinfogains.append(information_gain(states,graphs,iprevState,[],nodeNames[n],discreteVals[i],likelihoods,priorG)[0])
    optimalpos = np.nonzero((np.around(np.array(expinfogains),2) == round(max(expinfogains),2)))[0].tolist()
    indOpt = choice(optimalpos)
    optimalIntervention = interventions[indOpt]
    infogainfromOptimal = expinfogains[indOpt]
    return optimalIntervention,infogainfromOptimal, expinfogains, interventions



def mostchange_intervention(states,graphs,iprevState,nodeNames,discreteVals,likelihoods,priorG):
    interventions = []
    expChange = []
    expChangeNAIVE = []
    expChangeAll = []
    for n in range(len(nodeNames)):
        for i in range(len(discreteVals)):
            interventions.append([nodeNames[n],discreteVals[i]])
            [expchanges, expchangesNAIVE,expChangesAll] = exp_changes(states,graphs,iprevState,[],nodeNames[n],discreteVals[i],likelihoods,priorG)
            expChange.append(expchanges)
            expChangeAll.append(expChangesAll)
            expChangeNAIVE.append(expchangesNAIVE)
    maxchangepos = np.nonzero((np.around(np.array(expChange),2) == round(max(expChange),2)))[0].tolist()
    # indOpt = choice(maxchangepos)
    # optimalIntervention = interventions[indOpt]
    # expchangefromHighest = expChange[indOpt]
    return expChangeAll, expChangeNAIVE, expChange,interventions


def count_links(paradigm, graphs, discreteVals,nodeNames,causalStrength,states, priorG):
    numChildren = np.array([[0]*len(nodeNames)]*len(graphs))
    numParents = np.array([[0]*len(nodeNames)]*len(graphs))
    numTotalLinks = np.array([[0]*len(nodeNames)]*len(graphs))
    numDifferentLinks = np.array([0.0]*len(nodeNames))
    parents = [[0]]*len(graphs)
    
    for g in range(len(graphs)):
        graph = graphs[g]   
        [graph, parents[g]] = build_graph(paradigm, discreteVals,graph,nodeNames,causalStrength,states[0],[])
        children = np.array(list(chain(*parents[g].values())))

        for n in range(len(nodeNames)):
            numChildren[g][n] = sum(children == nodeNames[n])
            numParents[g][n] = len(parents[g][nodeNames[n]])
            if g == len(graphs)-1:
                for n2 in range(len(nodeNames)):
                    if parents[0].values()[n2].count( nodeNames[n]) != parents[1].values()[n2].count(nodeNames[n]):
                        numDifferentLinks[n] += 1
        numTotalLinks[g] = numChildren[g] + numParents[g]
    expChildren = np.transpose(numChildren).dot(np.array(priorG))
    expParents = np.transpose(numParents).dot(np.array(priorG))
    expnumTotalLinks = np.transpose(numTotalLinks).dot(np.array(priorG))
    return expChildren, expParents, expnumTotalLinks, numDifferentLinks

def effect_overlap(graphs,paradigm,discreteVals,nodeNames,intervention,p,states):
    parents = []
    numpossible = []
    theseparents = np.arange(len(graphs), dtype=dict)
    
    #  Get parents of each node and possible observations possible 
    for g in graphs:
        [test, allParents] = build_graph(paradigm, discreteVals,g,nodeNames,p,states[0],[])
        theseparents[graphs.index(g)] = allParents
        parents.append(allParents.values())
        numpossible.append(sum([len(x) for x in parents[graphs.index(g)] if len(x)>0]))

    # Get overlap of results from intervening on a node in both graphs
    thesechildren = [getChildren(d) for d in theseparents]
    overlap = np.zeros(len(nodeNames))
    for n in nodeNames:
        overlap[nodeNames.index(n)] += len( set( thesechildren[0][n] ).intersection( set(thesechildren[1][n]) ))
        for c in thesechildren[0][n]:
            overlap[nodeNames.index(n)] += len( set( thesechildren[0][c] ).intersection( set(thesechildren[1][c]) ))
    return numpossible

# Information gain for all possible interventions given a current state
def infogain_int( states,graphs,iprevState,nodeNames,discreteVals,likelihoods,priorG ):
    # get information gain for each intervention (node: color)
    infogainInt = dict.fromkeys(nodeNames)
    for n in nodeNames:
        infogainInt[n] = dict.fromkeys(discreteVals)
        for i in discreteVals:
            infogainInt[n][i] = information_gain(states,graphs,iprevState,[],n,i,likelihoods,priorG)
    return infogainInt


def expchanges_int( states,graphs,iprevState,nodeNames,discreteVals,likelihoods,priorG ):
    # get information gain for each intervention (node: color)
    expchangesInt = dict.fromkeys(nodeNames)
    for n in nodeNames:
        expchangesInt[n] = dict.fromkeys(discreteVals)
        for i in discreteVals:
            expchangesInt[n][i] = exp_changes(states,graphs,iprevState,[],n,i,likelihoods,priorG)
    return expchangesInt



def PTS(states,paradigm,graphs,iprevState,nodeNames,discreteVals,likelihoods,priorG,causalStrength):
    # pdb.set_trace()
    # Get number of possible changes for each graph
    numpossible = effect_overlap(graphs,paradigm, discreteVals,nodeNames, [], causalStrength,states)
    
    # Get number of changes that can occur from interventing on each node 
    [individualChanges,_,_,interventions ]= mostchange_intervention(states,graphs,iprevState,nodeNames,discreteVals,likelihoods,priorG)
    individualChanges = np.array(individualChanges)[np.array(zip(*interventions)[1]) == discreteVals[1]]

    #  For each node for each graph what proportion of possible changes in the network can in principle be observed from intervention?
    propTotalActivity = np.array([np.array(individualChanges[x]/np.array(numpossible)) for x in range(len(individualChanges))])

    # Which node has maximum number of expected activity
    maxActByNode = np.array([max(propTotalActivity[i]) for i in range(len(propTotalActivity))])

    return maxActByNode


def PTS_outcome(states,paradigm,graphs,iprevState,nodeNames,discreteVals,likelihoods,priorG,causalStrength):
    # pdb.set_trace()
    # Get number of possible changes for each graph
    numpossible = effect_overlap(graphs,paradigm, discreteVals,nodeNames, [], causalStrength,states)
    
    # Get number of changes that can occur from interventing on each node 
    [individualChanges,_,_,interventions ] = mostchange_intervention(states,graphs,iprevState,nodeNames,discreteVals,likelihoods,priorG)
    individualChanges = np.array(individualChanges)[np.array(zip(*interventions)[1]) == discreteVals[1]]

    #  For each node for each graph what proportion of possible changes in the network can in principle be observed from intervention?
    propTotalActivity = np.array([np.array(individualChanges[x]/np.array(numpossible)) for x in range(len(individualChanges))])

    # Which node has maximum number of expected activity
    maxActByNode = np.array([max(propTotalActivity[i]) for i in range(len(propTotalActivity))])

    return maxActByNode


#  Other functions:

#  Get all possible states give a set of nodes and values they can take (does not need to be binary)
def getStates(nodeNames, discreteVals):
    states = [{}]
    for node in nodeNames:
        for s in range(len(states)):
            # Add node to previous states
            states[s][node] = discreteVals[0]
            # Append another copy
            states.append(states[s].copy())
            # And set to other binary value
            states[-1][node] = discreteVals[1]
    return states

#  SoftMax: takes value of one option, value of all options, and beta parameter (0: random, inf: Optimal), returns choice probability (works with arrays too, will return array with probabilities for each choice that should sum to 1)
def softMax(value,values,temp):
    return np.exp(np.array(value)/temp) / sum(np.exp(np.array(values)/temp))
    #t return (np.exp(beta*value))/ sum(np.exp(beta*np.array(values)))
def luceChoice(value,values):
    return np.array(value) / sum(np.array(values))

#  Dictionary with parents as keys and children as values
def getChildren( allParents ):
    allChildren = dict.fromkeys(allParents)
    for key, value in allChildren.iteritems():
        allChildren[key] =[]
    for n in allParents.keys():
        children = allParents[n]
        for c in children:
            allChildren[c].append(n)
    return allChildren

def Entropy(options):
    E = 0
    for p in options:
        E -= p * np.log2(p)
    return E 