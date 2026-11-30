import os
import getpass
import sys

user = getpass.getuser()
sys.path.append("/Users/"+user+"/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")
# sys.path.append("/Users/anna/Desktop/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")
os.chdir("/Users/"+user+"/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")
# os.chdir("/Users/anna/Desktop/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")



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
numprobs = len(varsByComp['Comparisontype'])/3
comparisons =  np.unique(varsByComp['Comparisontype']).tolist()

IGVals = [varsByComp['IG'][varsByComp['Comparisontype'] == comp] for comp in varsByComp['Comparisontype']] 


numsubjects = 105


####################################
## Fit mixture from combined model #
####################################

# 1. Load from file and make sure zeros are zeros
weightmixture = np.array(pd.read_csv("mixture.csv")['mixture'])
weightmixture[weightmixture<0] = 0.0
subjectno = len(weightmixture)

# Fit a and b, holding loc and scale constant
mixparam = beta.fit(weightmixture,floc = 0, scale = 1)


# Plot
x = np.linspace(0,1,100)
pdf_mix = beta.pdf(x,mixparam[0],mixparam[1])
plt.plot(x,pdf_mix,'r-')
plt.hist(weightmixture,normed=1,alpha=.3)

plt.show()


# Generate random number of this distribution

nums = np.random.beta(mixparam[0],mixparam[1],subjectno)


####################################
## Fit temp from combined model #
####################################

# 1. Load from file and make sure zeros are zeros
weighttemp = np.array(pd.read_csv("temp.csv")['temp'])
weighttemp[weighttemp<0] = 0.0

# Fit a and b, holding location constant 
tempparam = gamma.fit(weighttemp,floc=0) 


# Plot
x = np.linspace(0,3,100)
pdf_mix = gamma.pdf(x,tempparam[0],scale = tempparam[2])
plt.plot(x,pdf_mix,'r-')
plt.hist(weighttemp,normed=1,alpha=.3,range = [0,3])

plt.show()


# Generate random number of this distribution
nums = np.random.gamma(tempparam[0],tempparam[2],subjectno)


# Combined model
mu = .5
kappa = 2.4
shape = 2.4
rate = 11.1

# IG Only
shape = 2.5 
rate = 6.3

# PTS only
shape = 5
rate = 15.7



# Simulate Parameters from combined model

n_iter = 1000

samples =  [[] for i in range(numprobs)]

for i in range(n_iter):
	# Draw both parameters for all subjects
	# mixtures = np.random.beta(mu*kappa,(1-mu)*kappa,numsubjects)
	temps = np.random.gamma(shape,scale = 1/rate,size = numsubjects)
	temps[temps<0.1] = 00.1
	mixtures = np.zeros(numsubjects)
	
	# # Alternative: bootstrap from best fits
	# randomsample = [random.randrange(numsubjects) for i in range(numsubjects)]
	# mixtures = weightmixture[randomsample]
	# temps = weighttemp[randomsample]
	# temps[temps<0.1] = 00.1

	# Simulate Choices in each problem
	for p in comparisons:
		indP = varsByComp['Comparisontype'] == p
		IGVals = varsByComp['IG'][indP]
		PTSVals  = varsByComp['propTotalMax'][indP]
		choices = np.zeros(3)
		for s in range(numsubjects):
			values = mixtures[s] * IGVals + (1-mixtures[s]) * PTSVals
			probs = softMax(values,values,temps[s])
			if math.isnan(sum(probs)):
				pdb.set_trace()
			choices += np.random.multinomial(1,probs)
		choices = choices / numsubjects
		samples[comparisons.index(p)].append(choices.tolist())

	# choices = choices / numsubjects
	# samples.append(choices.tolist())

f = open('combinedModelSamples.js','w')
f.write('var allsamples = ' + str(json.dumps(samples)))
f.close()






########################################################
# Alternative: Sample directly from posterior of theta and tau
########################################################

tauSamples = pd.read_csv("tauSamples.csv")
tauSamples = tauSamples.as_matrix()[:,1:106].reshape(-1,)
thetaSamples = pd.read_csv("thetaSamples.csv")
thetaSamples = thetaSamples.as_matrix()[:,1:106].reshape(-1,)

tauIG = pd.read_csv("thetaSamples.csv")
thetaSamples = thetaSamples.as_matrix()[:,1:106].reshape(-1,)

IGtauSamplesIG = pd.read_csv("tauIG.csv")
IGtauSamplesIG = IGtauSamplesIG.as_matrix()[:,1:106].reshape(-1,)


IGshapeSamplesIG = pd.read_csv("shapeIG.csv")['x']

IGrateSamplesIG = pd.read_csv("rateIG.csv")['x']




n_iter = 1000

samples =  [[] for i in range(numprobs)]

for i in range(n_iter):
	# Draw both parameters for all subjects
	# mixtures = np.random.beta(mu*kappa,(1-mu)*kappa,numsubjects)
	shape = np.random.choice(IGshapeSamplesIG)
	rate = np.random.choice(IGrateSamplesIG)
	temps = np.random.gamma(shape,scale = 1/rate,size = numsubjects)
	temps[temps<0.1] = 00.1
	mixtures = np.ones(numsubjects)
	# mixtures = np.random.choice(thetaSamples,numsubjects)
	
	# # Alternative: bootstrap from best fits
	# randomsample = [random.randrange(numsubjects) for i in range(numsubjects)]
	# mixtures = weightmixture[randomsample]
	# temps = weighttemp[randomsample]
	# temps[temps<0.1] = 00.1

	# Simulate Choices in each problem
	for p in comparisons:
		indP = varsByComp['Comparisontype'] == p
		IGVals = varsByComp['IG'][indP]
		PTSVals  = varsByComp['propTotalMax'][indP]
		choices = np.zeros(3)
		for s in range(numsubjects):
			values = IGVals   * mixtures[s] * IGVals + (1-mixtures[s]) * PTSVals
			probs = softMax(values,values,temps[s])
			if math.isnan(sum(probs)):
				pdb.set_trace()
			choices += np.random.multinomial(1,probs)
		choices = choices / numsubjects
		samples[comparisons.index(p)].append(choices.tolist())

	# choices = choices / numsubjects
	# samples.append(choices.tolist())

f = open('IGModelSamplesNoah.js','w')
f.write('var allsamples = ' + str(json.dumps(samples)))
f.close()



