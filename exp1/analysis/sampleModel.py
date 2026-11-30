import sys
# sys.path.append("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")
# sys.path.append("/Users/anna/Desktop/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")

sys.path.append("/Users/gureckisadmin/Dropbox/NYU/ActiveCausalLearning - GIT/AllExpCode")


import os
# os.chdir("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")
# os.chdir("/Users/anna/Desktop/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")
os.chdir("/Users/gureckisadmin/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")


import pdb
import numpy as np
from scipy import stats
from scipy import optimize
import matplotlib.pyplot as plt
import pickle
import pandas as  pd
from random import choice
from scipy.stats import gamma, beta

# Softmax activation function
def softMax(value,values,temp):
    return np.exp(np.array(value)/temp) / sum(np.exp(np.array(values)/temp))



#  Load necessary datafiles
PTSOptionsAll = pd.read_csv("PTOptionsAll.csv")
IGOptionsAll = pd.read_csv("IGOptionsAll.csv")
subjectNo = pd.Series.from_csv("subjectNo.csv",index_col=False,header=0)
AllChoices = pd.read_csv("allChoices.csv",header=False)
AllChoices = np.array(AllChoices['choices'])  
PTSOptionsAll = PTSOptionsAll[['N1','N2','N3']].as_matrix()
IGOptionsAll = IGOptionsAll[['N1','N2','N3']].as_matrix()



def logPosterior( temp, shape,rate, choices, options, subjects ):
	priorShape = 1
	priorRate = .1

	pchoice = np.zeros(shape = (len(choices),))
	for c in range(len(choices)):
		pchoice[c] = softMax(options[c][choices[c]],options[c],temp[int(subjects[c])])
	likdata = np.sum(np.log(pchoice))

	# P(s) * P(r)
	lprob_phi = np.log(gamma.pdf(shape,priorShape,scale = 1/priorRate) * gamma.pdf(shape,priorShape,scale = 1/priorRate) )

	# P(tau|s,r)
	probTaus = gamma.pdf(temp,shape, scale = 1/rate)

	# tau of 0 breaks softmax, so make it really small, if it's 0
	probTaus[probTaus==0] = 0.000000001

	# Sum for all
	lprob_tau = np.sum(np.log(probTaus)) 
	# Joint posterior: log(P(s,r,tau|data))
	return   lprob_phi + lprob_tau + likdata



# Ty values from stan
temps = pd.read_csv("test.csv")['x']
currentLP = logPosterior(temps, 2.529136, 6.332207 , AllChoices, IGOptionsAll, subjectNo-1 )





# Metropolos Hasings that!

# 10 Parameters, 100
nsamples = 1000

# Initialize parameters tau (from previous samples )
params =  [ 0.65434093,  0.11651834,  1.38943325,  0.17746364,  0.1592189 ,
        0.21349903,  0.48577867,  0.32669174,  0.70642114,  0.3636383 ,
        0.28421178,  0.18918185,  0.40485737,  0.24224758,  0.19948894,
        0.34222617,  1.06029974,  0.15100703,  0.1328354 ,  0.37699277,
        0.46243775,  0.4162271 ,  0.2622306 ,  0.46842361,  0.4841348 ,
        0.25530019,  0.29158067,  0.94891062,  0.34249587,  0.11716147,
        0.09609156,  1.07731631,  0.19831527,  0.14540022,  0.53946411,
        0.53435466,  0.20838856,  0.19989034,  0.31858045,  0.33367538,
        0.37082902,  0.12549072,  0.06199575,  0.48391498,  0.39734935,
        0.29676034,  0.67302743,  0.39229671,  0.83714852,  0.35839846,
        0.38937215,  0.3619257 ,  0.32232914,  1.12158637,  0.13862046,
        0.28579797,  0.34934282,  0.34939936,  0.22414723,  1.55768032,
        0.13128846,  0.09745482,  0.28643525,  0.22734884,  0.64630495,
        0.19014041,  0.26949911,  1.31430592,  1.31747472,  0.19504506,
        0.35902784,  0.24492396,  0.91841157,  0.17120562,  0.30683639,
        0.4777557 ,  0.42422909,  0.73734949,  0.2387255 ,  0.39183014,
        0.10139086,  0.33808175,  0.37926238,  0.19161813,  0.39922073,
        0.25735465,  0.26233441,  0.28412755,  0.50901764,  0.42376312,
        0.42251222,  0.08612011,  0.3205752 ,  1.03420525,  0.2423544 ,
        0.49748921,  0.55097401,  0.51573861,  0.5385843 ,  0.50264065,
        0.59921443,  0.33562256,  0.2453278 ,  0.6393342 ,  0.27589929]

# Add s and r
np.array(params.extend([1.56433522,  3.56588691])) 

# params = np.random.uniform(0,2,107)

# Get current log posterior
currentLP = logPosterior(params[0:105], params[105] ,params[106] , AllChoices, PTSOptionsAll, subjectNo-1 )

# Initialize matrix with samples
samples = np.empty(shape = (nsamples,107))

# Then sample
for s in range(nsamples):
	next = 0
	while next == 0:
		# Make a proposal
		proposals = np.random.normal(0,.02,105).tolist()
		proposals.extend(np.random.normal(0,.05,2))
		newparams = params+proposals

		# New log posterior
		newLP = logPosterior(newparams[0:105], newparams[105], newparams[106], AllChoices, PTSOptionsAll, subjectNo-1 )

		#  Probability of moving
		pmove =  np.min([np.exp(newLP-currentLP),1])
		Move = np.random.binomial(1,pmove)

		if Move == 1:
			samples[s] = newparams
			params = newparams
			print newLP
			currentLP = newLP
			next = 1

# Get average of samples
np.mean(samples, axis=0)

tempSamples = [samples[i,0] for i in range(nsamples)]

shapeSamples = [samples[i,105] for i in range(nsamples)]
rateSamples = [samples[i,106] for i in range(nsamples)]


# Compare
IGTempUsingHyp = np.mean(samples, axis=0)[0:105]
plt.scatter(IGTempUsingHyp, IGTemp)
plt.ylim([0,2])
plt.show()




###########################################
######### Same for combined model #########
###########################################

def logPosteriorMiX( temp, mix,shape,rate,mu,kappa, choices, optionsIG, optionsPT, subjects ):
	priorShape = 1
	priorRate = .1
	priorA = 1
	priorB = 1
	
	pchoice = np.zeros(shape = (len(choices),))
	

	for c in range(len(choices)):
		subject = int(subjects[c])
		values = mix[subject] * optionsIG[c] + (1-mix[subject]) * optionsPT[c]

		pchoice[c] = softMax(values[choices[c]],values,temp[subject])

	likdata = np.sum(np.log(pchoice))

	# pdb.set_trace()
	# P(s) * P(r)
	lprob_sr = np.log(gamma.pdf(shape,priorShape,scale = 1/priorRate) * gamma.pdf(shape,priorShape,scale = 1/priorRate))

	lprob_mukappa = np.log(beta.pdf(mu, priorA,priorB) * gamma.pdf(kappa,priorShape,scale = 1/priorRate))

	# P(tau|s,r)
	probTaus = gamma.pdf(temp,shape, scale = 1/rate)

	# tau of 0 breaks softmax, so make it really small, if it's 0
	probTaus[probTaus==0] = 0.000000001

	# Sum for all
	lprob_tau = np.sum(np.log(probTaus)) 

	probMixes = beta.pdf(mix,mu*kappa,(1-mu)*kappa)
	probMixes[probMixes==0] = 0.000000001

	lprob_mix = np.sum(np.log(probMixes)) 
	# pdb.set_trace()
	# Joint posterior: log(P(s,r,tau,mu,kappa,mix|data))
	return   lprob_sr + lprob_tau + likdata + lprob_mix
	



logPosteriorMiX(np.random.gamma(1,scale = 1/.1, size=105), np.random.beta(1,1, size=105),1,1,.5,.1,AllChoices,IGOptionsAll,PTSOptionsAll,subjectNo-1)

# Initialize Parameters
temp = np.array(pd.read_csv("test2.csv")['x'])#np.random.gamma(1,scale = 1/.1, size=105)
mix = np.array(pd.read_csv("test3.csv")['x'])
shape = 2.4
rate = 11.3
mu = .3
kappa = 11.8

nsamples = 500

# Get current log posterior
currentLP = logPosteriorMiX(temp,mix,shape,rate,mu,kappa,AllChoices,IGOptionsAll,PTSOptionsAll,subjectNo-1)


# Initialize matrix with samples
samples = np.empty(shape = (nsamples,214))

# Then sample
for s in range(nsamples):
	next = 0
	while next == 0:
		# Make a proposal
		ntemp = temp + np.random.normal(0,.01,105)
		nmix = mix + np.random.normal(0,.01,105)
		nshape = shape + np.random.normal(0,.01)
		nrate = rate + np.random.normal(0,.01)
		nmu = mu + np.random.normal(0,.01)
		nkappa = kappa + np.random.normal(0,.01)
		# pdb.set_trace()
		# New log posterior
		newLP = logPosteriorMiX(ntemp,nmix,nshape,nrate,nmu,nkappa,AllChoices,IGOptionsAll,PTSOptionsAll,subjectNo-1)

		#  Probability of moving
		pmove =  np.min([np.exp(newLP-currentLP),1])
		# print pmove
		Move = np.random.binomial(1,pmove)
		
		if Move == 1:
			samples[s] = np.append(np.concatenate((temp,mix)),(shape,rate,mu,kappa))
			[temp,mix,shape,rate,mu,kappa] = [ntemp,nmix,nshape,nrate,nmu,nkappa]
			print newLP
			currentLP = newLP
			next = 1

# Get average of samples
np.mean(samples, axis=0)

tempSamples = [samples[i,0] for i in range(nsamples)]

shapeSamples = [samples[i,105] for i in range(nsamples)]
rateSamples = [samples[i,106] for i in range(nsamples)]