import os
import getpass

user = getpass.getuser()

os.chdir("/Users/"+user+"/Dropbox/NYU/BiasedSampling/Data")

# from flask_sqlalchemy import SQLAlchemy
import matplotlib.pyplot as plt
from scipy.stats import norm, beta, binom

import json 
import numpy as np
import matplotlib
import scipy as sp
import scipy.stats as sps
import pandas as pd
import math
import pdb
from scipy import optimize
from random import choice
# from numba import jit,autojit
from numpy import arange
import timeit

choiceData = pd.read_csv("choiceData.csv")
sampleData = pd.read_csv("sampleData.csv")

sampleData['nHeads'] = sampleData.currentStrength * (sampleData.sampleno +1)
sampleData['nTails'] = (sampleData.sampleno +1) - sampleData.nHeads

maxSamples = 24
sampleCost = 0.05
possiblePayoff = 2.0
stopRule =  0
stopCondNames = ["Est. theta>.5","Est. theta"]#"Est. for gamble"]
alpha = 1.0
tau = .3


# plan for coding this:
# [FIXED] Make PHeads matrix that predicts probability of next sample
# [FLEXIBLE] Make P_Payoff Matrix with payoff probabilities from payoff_stopping functions, possibly 
# @autojit
def softMax(value,values,temp):
    return np.exp(np.array(value)/temp) / sum(np.exp(np.array(values)/temp))


# @autojit
def payoff_stopping(posterior, possiblePayoff,alpha): 

    # Choose option with MAP
    if (posterior.mean() == .5):
        pcorrect = .5
    else:
        choice = posterior.mean()>.5
        pHead = posterior.sf(.5)
        pcorrect = choice * pHead + (1-choice) *  (1-pHead)

    # w_pcorrect = np.exp(-(-(np.log(pcorrect)))**alpha)
    # w_pcorrect = pcorrect*alpha
    w_possiblePayoff = possiblePayoff*alpha

        # Current expected payoff from stopping
    return pcorrect * w_possiblePayoff


# @autojit
def payoff_stopping2(posterior, possiblePayoff,  alpha):
    """Returns expected payoff when correct answers are scored as theta estimates within +/- .1 of the true theta"""
    # Discretize thetas
    vals = np.linspace(0,1, num =1000)
    # PDF of posterior
    distPDF = posterior.pdf(vals)
    # step function (sum of .2-length interval)
    stepFun = np.ones(200)
    # Convolve and return central part
    convolved = np.convolve(distPDF,stepFun,mode='same')
    # Get theta at max
    choice = np.where(convolved==np.max(convolved))[0][0]/1000.0
    # Get pcorrect given the continuous posterior
    pcorrect = posterior.cdf(choice+.1)-posterior.cdf(choice-.1)

    # w_pcorrect = np.exp(-(-(np.log(pcorrect)))**alpha)
    # w_pcorrect = pcorrect*alpha
    w_possiblePayoff = possiblePayoff*alpha
    # Current expected payoff from stopping
    return pcorrect * w_possiblePayoff




# @autojit
def get_Mats(maxSamples,sampleCost,possiblePayoff,stopRule, alpha, tau):
    """Returns stopping matrix of size maxSamples x maxSamples+1 (possible number of heads), entries are true or false for continue or stop, and false for impossible"""
    # alpha = 1
    # stopRule = 1 
    # tau = 1
    # stopMatrix = np.empty(shape=(maxSamples+1,maxSamples+1))
    payoffMatrix = np.zeros(shape=(maxSamples+1,maxSamples+1))
    # payoffMatrix.fill(np.nan)
    # payoffcontMatrix = np.empty(shape=(maxSamples+1,maxSamples+1))
    # payoffstopMatrix = np.empty(shape=(maxSamples+1,maxSamples+1))
    pcontMatrix = np.zeros(shape=(maxSamples+1,maxSamples+1))
    # pcontMatrix.fill(np.nan)
    # pContMatrix = np.empty(shape=(maxSamples+1,maxSamples+1))
    # confMatrix = np.empty(shape=(maxSamples+1,maxSamples+1))
    
    # allSamples = range(maxSamples+1)
    # samplesRev.reverse()


    for sample in range(maxSamples+1):
        sampleSize = maxSamples-sample
        for heads in range(sampleSize+1):
            tails = sampleSize - heads
            if heads>=tails:
                # Current belief
                currentBelief  = beta(1+heads,1+(sampleSize-heads))
                
                if stopRule == 1:
                    payoffStop = payoff_stopping(currentBelief,possiblePayoff,alpha)

                elif stopRule==0:
                    payoffStop = payoff_stopping2(currentBelief,possiblePayoff, alpha)

                # payoffStop = 1.00

                pCorrect = payoffStop/possiblePayoff
                # confMatrix[heads][tails] = pCorrect
                # Subtract cost of sampling from stopping payoff
                payoffStop = payoffStop - sampleCost*(sampleSize)
                
                # If last sample: stop and save payoff from stopping
                if sampleSize == maxSamples:
                    pcontMatrix[heads][tails] = 0
                    # stopMatrix[heads][tails] = 0
                    # pContMatrix[heads][tails] = 0
                    payoffMatrix[heads][tails] = payoffStop  
                    payoffMatrix[tails][heads] = payoffStop  
                else:
                    pHead = currentBelief.sf(.5)
                    payoffCont = pHead * payoffMatrix[heads+1][tails] + (1-pHead) * payoffMatrix[heads][tails+1] 
                    # payoffcontMatrix[heads][tails] = payoffCont
                    # if payoffStop==payoffCont:
                    #     stopMatrix[heads][tails] = 0
                    # else:
                    #     stopMatrix[heads][tails] = payoffStop<payoffCont
                    pCont = softMax(payoffCont,[payoffStop,payoffCont],tau)
                    # pCont  = .5
                    pcontMatrix[heads][tails]  = pCont
                    # if np.isnan(pCont):
                        # print "probability to continue is nan"
                        # print heads,tails,payoffCont,payoffStop
                        # pdb.set_trace()
                    payoffMatrix[heads][tails] = pCont*payoffCont+(1-pCont)*payoffStop
                    payoffMatrix[tails][heads] = pCont*payoffCont+(1-pCont)*payoffStop

    return pcontMatrix


alpha = 1
tau = .03


contMat = get_Mats(maxSamples,sampleCost,possiblePayoff,0, 1.0, .01)
contMat = contMat+contMat.T
diag_dind = np.diag_indices(maxSamples+1)
contMat[diag_dind] = contMat[diag_dind]/2

stopMat = [contMat]


for stopRule in [0]:
    masked_array = np.ma.array (stopMat[stopRule], mask=np.isnan(stopMat[stopRule]))
    cmap = matplotlib.cm.Greens
    cmap.set_bad('b',1.)
    
    fig, ax = plt.subplots(1)
    p = ax.pcolormesh(masked_array,cmap=cmap)
    ax.set_xlabel('No. Heads')
    ax.set_ylabel('No. Tails')
    ax.set_title(stopCondNames[stopRule])
    
    fig.colorbar(p)
plt.show()




# def ll_fixed_k( data ):
#     mu = np.mean(data)
#     sigma = np.std(data)
#     n = len(data)
#     logLik = -(n/2.0)*np.log(2.0*math.pi)-(n/2.0)*np.log(sigma**2.0) - 1.0/(2*sigma**2.0)*np.sum((data-mu)**2.0)
#     return mu,logLik



def ll_optim_scaled( params, data ):
    print 'parameters from fmin: '+str(params)
    # print 'fitting'
    tau = params[0]
    alpha = params[1]
    if tau<0.05: tau = 0.05

    # print tau, alpha

    global maxSamples
    global sampleCost
    global possiblePayoff
    stopRule = data.condition.tolist()[0]
    
    # Get matrix of probability of continuing
    contMat = get_Mats(maxSamples,sampleCost,possiblePayoff,stopRule, alpha, tau)    

    loglik = 0.0
    for i,sample in data.iterrows():
        logProb = np.log(sample.stopped*(1-contMat[sample.nHeads][sample.nTails])+((1-sample.stopped) * contMat[sample.nHeads][sample.nTails] ))
        loglik += logProb
        if not np.isfinite(logProb):
            print "loglik is not finite"
            print sample.nHeads,sample.nTails,sample.num,sample.trialno
            pdb.set_trace()
    print loglik
    return -loglik

# llhOptim = []
# for i, subj in sampleData.groupby(['num']):
#     print i
#     fit = ll_optim_scaled( [.1,1.2], subj )
#     llhOptim.append(fit)


# Define constraints for optimization
def cons1(x,arg2) :
    return x[1]
def cons2(x, arg2):
    return x[0]

# optimize.fmin( ll_optim_scaled,[.1,1.2], args=( subj, ) )

subj = sampleData[sampleData.num==4]
fit = optimize.fmin_cobyla(ll_optim_scaled,[.1,1.2],[cons1, cons2], args=(subj,))








#  Model with fixed number of samples
fixedKFits = [[],[]]
for i, subj in choiceData.groupby(['num']):
    fits = ll_fixed_k( subj.nsamples )
    fixedKFits[0].append(fits[0])
    fixedKFits[1].append(fits[1])


data = np.random.normal(3,1,20)
normal_ll([2,1],data
mu = np.mean(data)
sigma = 1
n=len(data)
logLik = -(n/2.0)*np.log(2.0*math.pi)-(n/2.0)*np.log(sigma**2.0) - 1.0/(2*sigma**2.0)*np.sum((data-mu)**2.0)