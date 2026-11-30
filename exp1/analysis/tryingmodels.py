import sys
sys.path.append("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")
sys.path.append("/Users/anna/Desktop/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")

sys.path.append("/Users/gureckisadmin/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")


import os
os.chdir("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")
os.chdir("/Users/anna/Desktop/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")
os.chdir("/Users/gureckisadmin/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")


import pdb
import numpy as np
from scipy import stats
from scipy import optimize
import matplotlib.pyplot as plt
import pickle
import pandas as  pd
from infogain import *
from random import choice

from numpy.random import normal, beta, multinomial

propTotalMax = pd.read_csv("PTOptionsAll.csv")
IGOptionsAll = pd.read_csv("IGOptionsAll.csv")
subjectNo = pd.Series.from_csv("subjectNo.csv",index_col=False,header=0)
AllChoices = pd.read_csv("allChoices.csv",header=False)
AllChoices = np.array(AllChoices['choices'])  
propTotalMax = propTotalMax[['N1','N2','N3']].as_matrix()
IGOptionsAll = IGOptionsAll[['N1','N2','N3']].as_matrix()


# Model using weights
def negloglikModel( params,choices,X,output = 1):
    options = [np.zeros(3,) for c in range(len(choices))]
    #  If temperature parameter is included, grab it here and remmove from paramsotherwise use default
    temp = 1
    # temp = params[0]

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



# Model using weights
def negloglikSingleModel( temp,choices,options, subjects, output = 1):

    pchoice = np.zeros(shape = (len(choices),))
    # pdb.set_trace()
    for c in range(len(choices)):
        # pchoice[c] = softMax(options[c][choices[c]],options[c],temp)
        pchoice[c]  =  softMax(options[c][choices[c]],options[c],temp)

    pdb.set_trace()
    if output ==1:
        return - np.sum(np.log(pchoice))
    else:
        return np.log(pchoice)

negloglikSingleModel(1, AllChoices, IGOptionsAll, subjectNo-1)

fit  = optimize.fmin(negloglikSingleModel,[1] * 105,args=(AllChoices, IGOptionsAll, subjectNo-1))


# Model using mixture parameter
def mixtureModel( params,choices,X,output = 1):
    options = [np.zeros(3,) for c in range(len(choices))]
    #  If temperature parameter is included, grab it here and remmove from paramsotherwise use default
    # temp = 1
    temp = params[0]
	# Force params to add to 1
    mix = params[1]
    # mix = 1/(mix/(1-mix))
    params = [mix,1-mix]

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





#  Run both models for each participant

def cons1(x,arg2, arg3) :
	return x[1]
def cons2(x, arg2, arg3):
	return -(x[1] -1)
def cons3(x, arg2, arg3):
	return x[0]


weightmixture = []
weighttemp = []
lik = []
for s in np.unique(subjectNo):
	print s
	# Fit for one subject at a time
	thisIndex = np.array(subjectNo ==s)
	fit = optimize.fmin_cobyla(mixtureModel,[1,0.5],[cons1, cons2,cons3], args=(AllChoices[thisIndex],[IGOptionsAll[thisIndex],propTotalMax[thisIndex]]))
	llh = mixtureModel(fit,AllChoices[thisIndex],[IGOptionsAll[thisIndex],propTotalMax[thisIndex]] )
	# pdb.set_trace()
	weightmixture.append(fit[1])
	weighttemp.append(fit[0])
	lik.append(llh)




def wcons1(x,arg2, arg3) :
	return x[1] 
def wcons2(x,arg2, arg3) :
	return x[2] 



IGMix = []
PTSMix = []
weightlik = []
for s in np.unique(subjectNo):
    print s
    # Fit for one subject at a time
    thisIndex = np.array(subjectNo ==s)

    wfit = optimize.fmin_cobyla(negloglikModel,[1,0,0],[wcons1, wcons2],args=(AllChoices[thisIndex],[IGOptionsAll[thisIndex],propTotalMax[thisIndex]]))

    llh = negloglikModel(wfit, AllChoices[thisIndex],[IGOptionsAll[thisIndex],propTotalMax[thisIndex]])

    # pdb.set_trace()
    IGMix.append(wfit[1])
    PTSMix.append(wfit[2])
    weightlik.append(llh)


# Compare resulting parameters and fits (transformed parameters and likelihoods should be the SAME!)
plt.scatter(weightlik,lik)
plt.scatter(1/(np.array(IGMix) + np.array(PTSMix)),temp)
plt.scatter(np.array(IGMix)/(np.array(IGMix) + np.array(PTSMix)),mixture)

# Write results of mixture models to files
pd.Series(weightmixture).to_csv("mixture.csv",header = ['mixture'])
pd.Series(weighttemp).to_csv("temp.csv",header = ['temp'])
pd.Series(lik).to_csv("lik.csv",header = ['lik'])



IGTemp = []

for s in np.unique(subjectNo):
    print s
    # Fit for one subject at a time
    thisIndex = np.array(subjectNo ==s)

    fit  = optimize.fmin(negloglikSingleModel,1,args=(AllChoices[thisIndex], IGOptionsAll[thisIndex], subjectNo[thisIndex]-1))

    # pdb.set_trace()
    IGTemp.append(fit[0])





# Try grid search of parameters

mixrange = (np.array(range(99))/100.0) + 0.01
temprange = (np.array(range(99))/100.0) + 0.02
thisIndex = np.array(subjectNo ==9 )

grid = np.zeros(shape=(99,99))
for temp in range(len(temprange)):
	for mixture in range(len(mixrange)):
		grid[temp,mixture] = mixtureModel([temprange[temp],mixrange[mixture]],AllChoices[thisIndex],[IGOptionsAll[thisIndex],propTotalMax[thisIndex]])

plt.pcolor(-grid, cmap = 'jet')
plt.show()

grid.to_csv("test.csv")





# ###### Multinomial likelihood
# Model using weights

def multinomLLH( params,choices,X,output = 1):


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




