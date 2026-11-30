setwd("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")

setwd("/Users/anna/Desktop/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")

trialdata = read.csv("trialdata5.csv")
blockdata = read.csv("blockdata5.csv")

allChoices = read.csv("allChoices.csv",header=FALSE)
allChoices = allChoices$V1 +1
N = length(allChoices)

IGOptionsAll = read.csv("IGOptionsAll.csv")
IGOptionsAll = as.matrix(IGOptionsAll)
LCOptionsAll = read.csv("LCOptionsAll.csv")
LCOptionsAll = as.matrix(LCOptionsAll)

PTOptionsAll = read.csv("PTOptionsAll.csv")
PTOptionsAll = as.matrix(PTOptionsAll)

subjectNo = read.csv("subjectNo.csv",header=FALSE)
subjectNo = subjectNo$V1 +1

subjectNo = as.numeric(factor(subjectNo,labels = 1:105))

blockdata$time = cut(blockdata$blockno, breaks=c(2,11,20,29), labels=c('early','middle','late'))
 models = read.csv("models.csv")



####################################
############ Version 2 #############
############ Stan ##################
####################################
library(rstan)
library(inline) 
library(Rcpp)
library(arm)
set_cppo("fast")  # for best running speed
# set_cppo('debug') # make debug easier




#################################################
# Model with one independent variable #
#################################################

models = data.frame(data = c('logllh','AIC'))
models$guessing = c(-3114.566, -2* -3114.566)

stanmodel = '
data {
  int N;
  int allChoices[N];
  vector[3] VarOptionsAll[N]; # An N dimensional array of 3-vectors  
}

parameters {
  real temp;
  real mix;
}


model {
  temp ~ gamma(2,2);
  mix ~ normal(0,100);

  for (i in 1:N) 
    allChoices[i] ~ categorical(softmax(mix * VarOptionsAll[i]/temp));   
}
'



#################################################
################ 1. IG ##########################
#################################################
mydata <- list(allChoices = allChoices, 
                    VarOptionsAll = IGOptionsAll[,2:4],
                    N = N)

fit1 <- stan(model_code = stanmodel, data = mydata, 
            iter = 500, chains = 1)
fit2 <- stan(fit = fit1, data = mydata, iter = 1000, chains = 2)
print(fit2)
plot(fit2)
traceplot(fit2)
# ?rstan::traceplot

samples <- extract(fit2, permuted = TRUE) # return a list of arrays 
estTemp = mean(samples$temp)
estMix = mean(samples$mix)

#  Get log likelihoods of model given best fitting param
llhIG <- log_prob(fit2,c(estTemp, estMix))
AICIG = 2 - 2 * llhIG
models$IG = c(llhIG,AICIG)


#################################################
################ 2.LC  ##########################
#################################################
mydata <- list(allChoices = allChoices, 
                    VarOptionsAll = LCOptionsAll[,2:4],
                    N = N)

fit1 <- stan(model_code = stanmodel, data = mydata, 
            iter = 500, chains = 1)
fit2 <- stan(fit = fit1, data = mydata, iter = 500, chains = 2)
print(fit2)
plot(fit2)
traceplot(fit2)
# ?rstan::traceplot

samples <- extract(fit2, permuted = TRUE) # return a list of arrays 
estTemp = mean(samples$temp)
estMix = mean(samples$mix)

#  Get log likelihoods of model given best fitting param
llhLC <- log_prob(fit2,c(estTemp, estMix))
AICLC = 2 - 2 * llhLC
models$LC = c(llhLC,AICLC)


#################################################
################ 2.PT  ##########################
#################################################
mydata <- list(allChoices = allChoices, 
                    VarOptionsAll = PTOptionsAll[,2:4],
                    N = N)

fit1 <- stan(model_code = stanmodel, data = mydata, 
            iter = 500, chains = 1)
fit2 <- stan(fit = fit1, data = mydata, iter = 500, chains = 2)
print(fit2)
plot(fit2)
traceplot(fit2)
# ?rstan::traceplot

samples <- extract(fit2, permuted = TRUE) # return a list of arrays 
estTemp = mean(samples$temp)
estMix = mean(samples$mix)

#  Get log likelihoods of model given best fitting param
llhPT <- log_prob(fit2,c(estTemp, estMix))
AICPT = 2 - 2 * llhPT
models$PT = c(llhPT,AICPT)


#################################################
# Combo Model #
#################################################
stanmodel = '
data {
  int N;
  int allChoices[N];
  vector[3] VarOptionsAll1[N]; # An N dimensional array of 3-vectors
  vector[3] VarOptionsAll2[N]; # An N dimensional array of 3-vectors  
}

parameters {
  real temp;
  real mix1;
  real mix2;
}


model {
  temp ~ gamma(2,2);
  mix1 ~ normal(0,100);
  mix2 ~ normal(0,100);

  for (i in 1:N) 
    allChoices[i] ~ categorical(softmax((mix1 * VarOptionsAll1[i] + mix2 * VarOptionsAll2[i])/temp));   
}
'



#################################################
# Combo Model: IG & PT#
#################################################
mydata <- list(allChoices = allChoices, 
                    VarOptionsAll1 = IGOptionsAll[,2:4],
                    VarOptionsAll2 = PTOptionsAll[,2:4],
                    N = N)

fit1 <- stan(model_code = stanmodel, data = mydata, 
            iter = 500, chains = 1)
fit2 <- stan(fit = fit1, data = mydata, iter = 500, chains = 2)
print(fit2)
plot(fit2)
traceplot(fit2)
# ?rstan::traceplot

samples <- extract(fit2, permuted = TRUE) # return a list of arrays 
estTemp = mean(samples$temp)
estMix1 = mean(samples$mix1)
estMix2 = mean(samples$mix2)


#  Get log likelihoods of model given best fitting param
llhIG_PT <- log_prob(fit2,c(estTemp, estMix1,estMix2))
AICIG_PT = 4 - 2 * llhIG_PT
models$IG_PT = c(llhIG_PT,AICIG_PT)



#################################################
# Combo Model: LC & PT#
#################################################
mydata <- list(allChoices = allChoices, 
                    VarOptionsAll1 = LCOptionsAll[,2:4],
                    VarOptionsAll2 = PTOptionsAll[,2:4],
                    N = N)

fit1 <- stan(model_code = stanmodel, data = mydata, 
            iter = 500, chains = 1)
fit2 <- stan(fit = fit1, data = mydata, iter = 500, chains = 2)
print(fit2)
plot(fit2)
traceplot(fit2)
# ?rstan::traceplot

samples <- extract(fit2, permuted = TRUE) # return a list of arrays 
estTemp = mean(samples$temp)
estMix1 = mean(samples$mix1)
estMix2 = mean(samples$mix2)


#  Get log likelihoods of model given best fitting param
llhLC_PT <- log_prob(fit2,c(estTemp, estMix1,estMix2))
AICLC_PT = 4 - 2 * llhLC_PT
models$LC_PT = c(llhLC_PT,AICLC_PT)



#################################################
# Versions of IG: Fit graph priors #
#################################################

# PROBLEM: HAVE TO ACTUALY WRITE INFOGAIN SCRIPT IN STAN, HMPHUS MAXIMUS


ind = trialdata$trialno == 1
graphs = as.numeric()

stanmodel = '
data {
  int N;
  int allChoices[N];
  vector[3] VarOptionsAll[N]; # An N dimensional array of 3-vectors  
}

parameters {
  real temp;
  real mix;
}


model {
  temp ~ gamma(2,2);
  mix ~ normal(0,100);

  for (i in 1:N) 
    allChoices[i] ~ categorical(softmax(mix * VarOptionsAll[i]/temp));   
}
'

#  From Python

IGPriorsllh = -2552.7289823937535
IGPriorsAIC = 10 - 2 * IGPriorsllh
models$IG_Priors = c(IGPriorsllh,IGPriorsAIC)


#################################################
# Versions of IG: Fit causal strength #
#################################################

#  From Python

IGCSllh = -2565.4679873669575
IGCS_AIC = 4 -  2 * -IGCSllh
models$IG_CS = c(IGCSllh,IGCS_AIC)




#################################################
# Plotting, etc. #
#################################################


rownames(models) = c("logllh","AIC")
models = models[,c("guessing","IG","IG_Priors","IG_CS","LC","PT","IG_PT","LC_PT")]

colors =  c(c("black"),rep("cornflowerblue",7))

names = c("Guessing","IG","IG-Priors","IG-CS","LC","Centrality","IG & Cent","LC & Cent")
barplot(as.matrix(models['logllh',]),names.arg = names,ylab='Log likelihood',xlab = "Model",col = "cornflowerblue")

#  Save models
 write.csv(models,file = "models.csv")







  #################################################
  # Modelling the effect of time on Accuracy: #
  # Logistic repeated measures ANOVA # 
  #################################################
  mydata <- list(choices = as.numeric(blockdata$correct), 
                      subjects = subjectNo,
                      types = blockdata$cond+1,
                      blocks = as.numeric(blockdata$time),
                      Nsubj = 105,
                      N = nrow(blockdata))

  stanmodel = '
  data {
    int N;
    int Nsubj;
    int choices[N];
    int subjects[N];
    int blocks[N];
    int types[N];
  }

  parameters {
    real BetaSubjects[Nsubj];
    real BetaBlock[3];
    real BetaType[3];
    real<lower=0> sigsub;
    real musub;
  }


  model {
    sigsub ~ cauchy(0,5);
    musub ~ cauchy(0,5);
    BetaSubjects ~ normal(0,sigsub);
    BetaBlock ~ cauchy(0,5);
    BetaType ~ cauchy(0,5);

    for (i in 1:N) 
      choices[i] ~  bernoulli_logit(BetaSubjects[subjects[i]]+BetaBlock[blocks[i]]+ BetaType[types[i]]+musub);
  }
  '

  fit1 <- stan(model_code = stanmodel, data = mydata, 
              iter = 1000, chains = 1)
  fit2 <- stan(fit = fit1, data = mydata, iter = 1000, chains = 2)
  print(fit2)
  traceplot(fit2)
  samples <- extract(fit2, permuted = TRUE) # return a list of arrays

  block1 = samples$BetaBlock[,1]
  block2 = samples$BetaBlock[,2] 
  block3 = samples$BetaBlock[,3] 

  Dif12 = block2- block1
  Dif23 = block3- block2

  CIDif12_lower = sort(Dif12)[length(Dif12)*.05]
  CIDif12_Upper = sort(Dif12)[length(Dif12) -length(Dif12)*.05 ]

  CIDif23_lower = sort(Dif23)[length(Dif23)*.05]
  CIDif23_Upper = sort(Dif23)[length(Dif23) -length(Dif23)*.05 ]



  meanBetaSubj = mean(samples$BetaSubjects)
  mu = mean(samples$musub)
  type = mean(samples$BetaType)
  meanblock1 = mean(block1)
  meanblock2 = mean(block2)
  meanblock3 = mean(block3)

  # Average probability correct in both blocks
  meanprobBlock1 = inv.logit(mu+meanBetaSubj+type+meanblock1)
  meanprobBlock2 = inv.logit(mu+meanBetaSubj+type+meanblock2)
  meanprobBlock3 = inv.logit(mu+meanBetaSubj+type+meanblock3)


# Probability correct for all samples
probBlock1 = inv.logit(mu+meanBetaSubj+type+block1)
probBlock2 = inv.logit(mu+meanBetaSubj+type+block2)
probBlock3 = inv.logit(mu+meanBetaSubj+type+block3)

Dif12Prob =  probBlock2 - probBlock1
Dif23Prob =  probBlock3 - probBlock2

CIDif12_lowerProb = sort(Dif12Prob)[length(Dif12Prob)*.05]
CIDif12_UpperProb = sort(Dif12Prob)[length(Dif12Prob) -length(Dif12Prob)*.05 ]

CIDif23_lowerProb = sort(Dif23Prob)[length(Dif23Prob)*.05]
CIDif23_UpperProb = sort(Dif23Prob)[length(Dif23Prob) -length(Dif23Prob)*.05 ]


#################################################
# Model with mixture parameters for each subject#
#################################################
mydata <- list(allChoices = allChoices, 
                    # IGOptionsAll = structure(X,.Dim = c(Xlen,N,3)),
                    IGOptionsAll = IGOptionsAll[,2:4],
                    LCOptionsAll = LCOptionsAll[,2:4],
                    PTOptionsAll = PTOptionsAll[,2:4],
                    subjects = subjectNo,
                    N = N)


stanmodel = '
data {
	int N;
	int allChoices[N];
	vector[3] IGOptionsAll[N]; # An N dimensional array of 3 vectors 
  vector[3] LCOptionsAll[N]; # An N dimensional array of 3 vectors 
  vector[3] PTOptionsAll[N]; # An N dimensional array of 3 vectors 
  int subjects[N];
}

parameters {
	real temp[105];
  # real mixIG[105];
  real mixLC[105];
  real mixPT[105];
}


model {
	temp ~ uniform(0,10);
  # mixIG ~ normal(0,100);
  mixLC ~ normal(0,50);
  mixPT ~ normal(0,50);

	for (i in 1:N) 
    allChoices[i] ~ categorical(softmax((mixLC[subjects[i]] * LCOptionsAll[i] + mixPT[subjects[i]] * PTOptionsAll[i])/temp[subjects[i]]));   
}
'

fit1 <- stan(model_code = stanmodel, data = mydata, 
            iter = 1000, chains = 4)
fit2 <- stan(fit = fit1, data = mydata, iter = 10000, chains = 4)

print(fit1)


# 
samples <- extract(fit1, permuted = TRUE) # return a list of arrays 
LCParamFits = samples$mixLC
PTParamFits = samples$mixPT
plot(colMeans(LCParamFits),colMeans(PTParamFits), ylim = c(0,20))
scatterCor(colMeans(LCParamFits),colMeans(PTParamFits),c('sd','sd'),datalabels =  1:105)
means = mean(samples)

hist(samples$mixLC)
# Get best fitting param
paramest = mean(samples$temp)
#  Get log likelihoods of model given best fitting param
lp <- log_prob(fit2,paramest)






####################################
############ Version 2 #############
############ JAGS ##################
####################################

library('rjags')
rjags::load.module("msm")
modelString2 = "
model {
  # test[] ~ dcat(p)
    for (i in 1:N) {
        allChoices[i] ~ dcat(p[i,])

        for (num in 1:3){
            for (x in 1:Xlen){
              prod[i,num,x] <- X[i,num,x] * params[x]
            }
             expNums[i,num] <- exp(sum(prod[i,num,])*invtemp)
        }

        for (opt in 1:3){
          p[i,opt] <- expNums[i,opt] / sum(expNums[i,])
    }
        
    }
    #  Temperature parameter of softMax
   invtemp ~ dunif(0, 30)
   for (p in 1: Xlen){
    params[p] ~ dnorm(0,.00001)
   }
}
"

writeLines(modelString2,con="example2.bug")
jags <- jags.model('example2.bug',
                   data = list('allChoices' = allChoices,
                               'N' = N,
                               'X' = X,
                               'Xlen' = Xlen
                               ),
                   n.chains = 4,
                   n.adapt = 100)

samples = coda.samples(jags,
             c('params'),
             10)

plot(samples)
test = as.matrix(samples)

