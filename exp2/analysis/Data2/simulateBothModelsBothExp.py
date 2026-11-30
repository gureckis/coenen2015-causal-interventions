import sys
sys.path.append("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")

import os
os.chdir("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")

from scipy.stats import gamma, beta
import scipy as sp
import numpy as np
import matplotlib.pyplot as plt
import pdb
from infogain import *
import pandas as pd
import math
import json
import random
# from pymc import *

varsByComp = pd.read_csv("varsByComp.csv")

nodeNames4 = ['N1','N2','N3','N4']
nodeNames3 = ['N1','N2','N3']

paradigm = 'onoff'
discreteVals = ['#993333','#339999']
states3 = getStates(nodeNames3,discreteVals)
states4 = getStates(nodeNames4,discreteVals)
priorG = [.5,.5]
causalStrength = .8
iprevState = 0


fourNodeComps =[['CC4', 'CCChainMix'],['CC4', 'Chain4'], ['Chain4', 'ChainEndNode'], ['ChainEndNode', 'LinktoCE'], ['Diamond', 'DiamondBottomChain'], ['LinktoCC', 'Chain4'], ['LinktoCC', 'LinktoCCRev'], ['Chain4', 'LinktoChain2'], ['LinktoCCRev','Chain4'],['LinktoCE','FourOneLink43'], ['LinktoCC','DiamondBottomChain'],['Diamond','LinktoCC'],['LinktoChain2First','Chain4'],['LinktoChain2First','LinktoCC'],['LinktoChain2First','CCChainMix'],['DiamondBottomChain','FourOneLink42'],['LinktomidChain2First','ChainEndNode'],['LinktomidChain2First','LinktoCE'],['LinktomidChain2First','Chain4'], ['LinktoCE', 'Chain4']
]
fourNodeComps.sort()

threeNodeComps = [['CC','CE'],['CC','CC1'], ['CC1','CE'], ['CE','CE1'],['CE','Chain'],['CE','ChaintoEnd'],['CE','ChainMidR'], ['CC','Chain'],['CC','ChaintoEnd'],['CC','ChainMidR'], ['Chain','ChaintoEnd'],['Chain','ChainMidR'],['Chain','ChainMidL'], ['Chain','ChainRev'],['Chain','ChainRevEnd'],['CC','OneLink21'], ['CC','OneLink13'], ['CC','OneLink12'], ['CE','OneLink21'], ['CE','OneLink13'], ['CE','OneLink12'], ['Chain','OneLink12'], ['Chain', 'OneLink13'], ['Chain', 'OneLink23'], ['Chain', 'OneLink21'], ['Chain','OneLink31'], ['Chain','OneLink32']]
threeNodeComps.sort()



fourNodeComps = [['TwoCC4', 'RevChain4'],
 ['TwoCC4', 'DiamondReverse'],
 ['TwoCC4', 'LinktoCCRev2'],
 ['TwoCC4', 'CCtoLinkRev'],
 ['Chain4', 'TwoCC4Rev'],
 ['Chain4', 'DiamondReverse'],
 ['Chain4', 'LinktoCCRev2'],
 ['Chain4', 'CCtoLinkRev'],
 ['Diamond', 'TwoCC4Rev'],
 ['Diamond', 'RevChain4'],
 ['Diamond', 'LinktoCCRev2'],
 ['Diamond', 'CCtoLinkRev'],
 ['LinktoCC', 'TwoCC4Rev'],
 ['LinktoCC', 'RevChain4'],
 ['LinktoCC', 'DiamondReverse'],
 ['LinktoCC', 'CCtoLinkRev'],
 ['CCtoLink', 'TwoCC4Rev'],
 ['CCtoLink', 'RevChain4'],
 ['CCtoLink', 'DiamondReverse'],
 ['CCtoLink', 'LinktoCCRev2']]

fourNodeComps.sort()


# Code to generate PTSComps by exhaustive pairing
# topComps = ['2CC4','Chain4','Diamond','LinktoCC','CCtoLink']
# BottomComps = ['2CC4Rev','RevChain4','DiamondReverse','LinktoCCRev2','CCtoLinkRev']
# PTSComps = []
# for top in topComps:
# 		for bot in BottomComps:
# 			if not (topComps.index(top) == BottomComps.index(bot)):
# 				PTSComps.append([top,bot])


likelihoods3 = get_likelihoods(paradigm, np.unique(np.array(threeNodeComps)).tolist(), nodeNames3,discreteVals,states3,causalStrength)
likelihoods4 = get_likelihoods(paradigm, np.unique(np.array(fourNodeComps)).tolist(), nodeNames4,discreteVals,states4,causalStrength)

 # likelihoods4PTS = get_likelihoods(paradigm, np.unique(np.array(PTSComps)).tolist(), nodeNames4,discreteVals,states4,causalStrength)





comparisons = fourNodeComps
states = states4
nodeNames = nodeNames4
likelihoods = likelihoods4

performance = []

for sim in range(500):
	for c in range(len(comparisons)):
		graphs = comparisons[c]
		truegraph = graphs[int(np.round(np.random.rand()))]

		# # PTS
		PTSvalues = np.array(PTS(states,paradigm,graphs,iprevState,nodeNames,discreteVals,likelihoods,priorG,causalStrength))
		intervention = np.where(PTSvalues == max(PTSvalues))[0]

		# # # IG
		# [intervention,_,_,_] = optimal_intervention(states,graphs,iprevState,nodeNames,discreteVals,likelihoods,priorG)
		# intervention = np.where(np.array(nodeNames) == intervention[0])[0]



		# If more than one max, choose randomly
		if len(intervention)>1:
			intervention = np.random.randint(0, len(intervention))

		stateLik = state_likelihoods(paradigm, discreteVals,truegraph,nodeNames,causalStrength,states[iprevState],{nodeNames[intervention]:discreteVals[1]},states)
		indNew = np.random.multinomial(1,stateLik)
		inewState = np.where( indNew == 1 )[0][0]
		# print stateLik, inewState

		[_, _,posterior,_]  = information_gain(states,graphs,iprevState,inewState,nodeNames[intervention], discreteVals[1],likelihoods, priorG)
		posterior = np.array(posterior)
		# print posterior
		chosen = np.where(posterior == max(posterior))[0]
		# print choice
		# If more than one max, choose randomly
		if len(chosen)>1:
			chosen = np.random.randint(0, len(chosen))

		correct = graphs[chosen] == truegraph
		# if correct == False: print(graphs)
		performance.append(correct)


mat = np.matrix(np.array(performance))
mat = mat.reshape(500,20)
np.mean(mat, axis=0)
np.mean(performance)
