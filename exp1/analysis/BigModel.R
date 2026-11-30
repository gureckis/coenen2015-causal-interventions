setwd("/Users/gureckisadmin/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")

setwd("/Users/anna/Desktop/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")


setwd("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")


trialdata = read.csv("trialdata5.csv")
allChoices = read.csv("allChoices.csv",header=TRUE)
allChoices = allChoices$choices +1
N = length(allChoices)

IGOptionsAll = read.csv("IGOptionsAll.csv")
IGOptionsAll = as.matrix(IGOptionsAll)

# LCOptionsAll = read.csv("LCOptionsAll.csv")
# LCOptionsAll = as.matrix(LCOptionsAll)

PTOptionsAll = read.csv("PTOptionsAll.csv")
PTOptionsAll = as.matrix(PTOptionsAll)




subjectNo = read.csv("subjectNo.csv", header = TRUE)
subjectNo = subjectNo$subject +1

subjectNo = as.numeric(factor(subjectNo,labels = 1:105))
ind = trialdata$trialno == 1

library(rstan)
library(inline) 
library(Rcpp)
set_cppo("fast")  # for best running speed
# set_cppo('debug') # make debug easier





#################################################
####### IG Model with overall temp parameter #######
#################################################

mydata <- list(allChoices = allChoices, 
                    # IGOptionsAll = structure(X,.Dim = c(Xlen,N,3)),
                    IGOptionsAll = IGOptionsAll[,2:4],
                    subjects = subjectNo,
                    N = N)


stanmodel = '
data {
  int N;
  int allChoices[N];
  vector[3] IGOptionsAll[N]; # An N dimensional array of 3 vectors 
  int subjects[N];
}

parameters {
  real<lower=0> temp;
}



model {
  temp ~ gamma(1,.1);
  for (i in 1:N) 
    allChoices[i] ~ categorical(softmax( IGOptionsAll[i]/temp ));   
}
'

fit1 <- stan(model_code = stanmodel, data = mydata, 
            iter = 100, chains = 1)
fit2 <- stan(fit = fit1, data = mydata, iter = 1000, chains = 2)

print(fit2)
samples <- extract(fit2, permuted = TRUE) # return a list of arrays 







#################################################
# Full Model with mixture parameters for each subject#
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
  	vector[3] PTOptionsAll[N]; # An N dimensional array of 3 vectors 
  	int subjects[N];
}

parameters {
  real mixIG[105];
  real mixPT[105];
  real PopMixIG;
  real PopMixPT;
  real<lower=0> sigMixIG;
  real<lower=0> sigMixPT;
}


model {
	PopMixIG ~ normal(0,100);
	PopMixPT ~ normal(0,100);
	sigMixIG ~ gamma(1,.1);
	sigMixPT ~ gamma(1,.1);
  mixIG ~ normal(PopMixIG,sigMixIG);
  mixPT ~ normal(PopMixPT,sigMixPT);

	for (i in 1:N) 
    allChoices[i] ~ categorical(softmax(( mixPT[subjects[i]] * PTOptionsAll[i]+  mixIG[subjects[i]] * IGOptionsAll[i])));  
}
'

fit1 <- stan(model_code = stanmodel, data = mydata, 
            iter = 100, chains = 1)
fit2 <- stan(fit = fit1, data = mydata, iter = 1000, chains = 2)

print(fit2)
samples <- extract(fit2, permuted = TRUE) # return a list of arrays 

write.csv(samples,file = 'BigModelAllParams.csv')
# 
LCParamFits = samples$mixIG
PTParamFits = samples$mixPT
plot(colMeans(LCParamFits),colMeans(PTParamFits), ylim = c(0,20))
scatterCor(colMeans(LCParamFits),colMeans(PTParamFits),c('sd','sd'),datalabels =  1:105)
means = mean(samples)

plot(colMeans(samples$mixLC))

hist(samples$mixLC)
hist(samples$mixPT)



# Get best fitting param
paramest = mean(samples$temp)
#  Get log likelihoods of model given best fitting param
lp <- log_prob(fit2,paramest)





#################################################
# IG Model with hyperparameters for each subject#
#################################################
mydata <- list(allChoices = allChoices, 
                    # IGOptionsAll = structure(X,.Dim = c(Xlen,N,3)),
                    IGOptionsAll = IGOptionsAll[,2:4],
                    subjects = subjectNo,
                    N = N)


stanmodel = '
data {
  int N;
  int allChoices[N];
  vector[3] IGOptionsAll[N]; # An N dimensional array of 3 vectors 
  int subjects[N];
}

parameters {
  real<lower=0> temp[105];
  real<lower=0>  tempshape;
  real<lower=0>  temprate;
}



model {
  temp ~ gamma(tempshape,temprate);
  tempshape ~ gamma(1,.1);
  temprate ~ gamma(1,.1);
  for (i in 1:N) 
    allChoices[i] ~ categorical(softmax( IGOptionsAll[i]/temp[subjects[i]] ));   
}
'

fit1 <- stan(model_code = stanmodel, data = mydata, 
            iter = 100, chains = 1)
fit2 <- stan(fit = fit1, data = mydata, iter = 1000, chains = 2)

print(fit2)
samplestest <- extract(fit2, permuted = TRUE) # return a list of arrays 
mean(samplestest$tempshape)
mean(samplestest$temprate)


#################################################
# PT Model with mixture parameters for each subject#
#################################################

mydata <- list(allChoices = allChoices, 
                    # IGOptionsAll = structure(X,.Dim = c(Xlen,N,3)),
                    PTOptionsAll = PTOptionsAll[,2:4],
                    subjects = subjectNo,
                    N = N)


stanmodel = '
data {
  int N;
  int allChoices[N];
  vector[3] PTOptionsAll[N]; # An N dimensional array of 3 vectors 
  int subjects[N];
}

parameters {
  real<lower=0> temp[105];
  real<lower=0>  tempshape;
  real<lower=0>  temprate;
}



model {
  temp ~ gamma(tempshape,temprate);
  tempshape ~ gamma(1,.1);
  temprate ~ gamma(1,.1);
  for (i in 1:N) 
    allChoices[i] ~ categorical(softmax( PTOptionsAll[i]/temp[subjects[i]] ));   
}
'

fit1 <- stan(model_code = stanmodel, data = mydata, 
            iter = 100, chains = 1)
fit2 <- stan(fit = fit1, data = mydata, iter = 1000, chains = 2)

print(fit2)
samplestest <- extract(fit2, permuted = TRUE) # return a list of arrays 
colMeans(samplestest$temp)
mean(samplestest$temprate)
log_prob(fit1,c(colMeans(samplestest$temp)))
 tapply(varsByComp$propTotalMax, list(varsByComp$Comparisontype),mean,na.rm=TRUE)


#################################################
####### IG and PT only: No hyperparameters ######
#################################################

mydata <- list(allChoices = allChoices, 

                    IGOptionsAll = IGOptionsAll[,2:4],
                    PTOptionsAll = PTOptionsAll[,2:4],
                    subjects = subjectNo,
                    N = N)


stanmodel = '
  data {
    int N;
    int allChoices[N];
    vector[3] IGOptionsAll[N]; # An N dimensional array of 3 vectors 
      vector[3] PTOptionsAll[N]; # An N dimensional array of 3 vectors 
      int subjects[N];
  }

  parameters {
    real<lower=0> mixIG[105]; # weight on IG values
    real<lower=0> mixPT[105];# weight on PT values
    # real PopMixIG; # Population mean
    # real PopMixPT;
    # real<lower=0> sigMixIG; # Population sig
    # real<lower=0> sigMixPT;
  }


  model {
    # PopMixIG ~ normal(0,100);
    # PopMixPT ~ normal(0,100);
    # sigMixIG ~ gamma(1,2);
    # sigMixPT ~ gamma(1,2);


    mixIG ~ gamma(1,.1);
    mixPT ~ gamma(1,.1);

    for (i in 1:N) 
      allChoices[i] ~ categorical(softmax( mixPT[subjects[i]] * PTOptionsAll[i]+  mixIG[subjects[i]] * IGOptionsAll[i])); 
  }
  '
 # Initialize model
mymodel <- stan(model_code = stanmodel, data = mydata, 
              iter = 1000, chains = 1)
# Get some more samples!
mymodel2 <- stan(fit = mymodel, data = mydata, iter = 1000, chains = 2)
# Extract 'em
samplesNoMix <- extract(mymodel, permuted = TRUE) # return a list of arrays 

# Inspect
print(mymodel2)
  
# Get some averages
m1 = colMeans(samplesNoMix$mixIG)
m2 = colMeans(samplesNoMix$mixPT)
write.table(cbind(m1,m2), file="CombinedModelParamsGamma.csv",sep= ",")


mean(samplesNoMix$sigMixIG)
mean(samplesNoMix$sigMixPT)


# Get best fitting param
≈ = c(m1,m2)
#  Get log likelihoods of model given best fitting param
lp <- log_prob(mymodel,upars = paramest)







#################################################
############## IG and PT ind mixing #############
#################################################


mydata <- list(allChoices = allChoices, 
                    # IGOptionsAll = structure(X,.Dim = c(Xlen,N,3)),
                    IGOptionsAll = IGOptionsAll[,2:4],
                    PTOptionsAll = PTOptionsAll[,2:4],
                    subjects = subjectNo,
                    N = N)


stanmodel = '
  data {
    int N;
    int allChoices[N];
    vector[3] IGOptionsAll[N]; # An N dimensional array of 3 vectors 
      vector[3] PTOptionsAll[N]; # An N dimensional array of 3 vectors 
      int subjects[N];
  }

  parameters {
    real<lower=0,upper=1> mixture[105];
    real<lower=0> mixIG[105];
    real<lower=0> mixPT[105];
  }




  model {
    mixture ~ beta(1,1);
    mixIG ~ gamma(1,.1);
    mixPT ~ gamma(1,.1);

    for (i in 1:N) 
      allChoices[i] ~ categorical(softmax( (mixture[subjects[i]] * mixPT[subjects[i]] * 2*PTOptionsAll[i]) +  ((1-mixture[subjects[i]]) * mixIG[subjects[i]] * 2*IGOptionsAll[i])))); 
  }
  '

fit1 <- stan(model_code = stanmodel, data = mydata, 
              iter = 10, chains = 1)

# Get some more samples!
fit2 <- stan(fit = fit1, data = mydata, iter = 1000, chains = 2)
# Extract 'em
samplesMix <- extract(fit2, permuted = TRUE) # return a list of arrays 


# Inspect
print(fit2)

 # Get best fitting param
bestParams = c(colMeans(samplesMix$mixture),colMeans(samplesMix$mixIG),colMeans(samplesMix$mixPT))


# bestParams = c()
# for(i in 1:105){
#   bestParams = append(bestParams,c(mean(samplesMix$mixture[,i]),mean(samplesMix$mixIG[,i]),mean(samplesMix$mixPT[,i])))
# }

# bestParams = rep(c(10,.1,20),105)
#  Get log likelihoods of model given best fitting param
lp <- log_prob(fit1, upars = bestParams)




#################################################
## IG and PT mixing NO WEIGHTS (doug's suggestion) #############
#################################################


mydata <- list(allChoices = allChoices, 
                    # IGOptionsAll = structure(X,.Dim = c(Xlen,N,3)),
                    IGOptionsAll = IGOptionsAll[,2:4],
                    PTOptionsAll = PTOptionsAll[,2:4],
                    subjects = subjectNo,
                    N = N)


stanmodel = '
  data {
    int N;
    int allChoices[N];
    vector[3] IGOptionsAll[N]; # An N dimensional array of 3 vectors 
      vector[3] PTOptionsAll[N]; # An N dimensional array of 3 vectors 
      int subjects[N];
  }

  parameters {
    real<lower=0,upper=1> mixture[105];
    real<lower=0> temp[105];
  }


  model {
    mixture ~ uniform(0,1);
    temp ~ gamma(1,.1);
    # weightedsum <- 1;

    for (i in 1:N) {
      allChoices[i] ~ categorical(softmax(  (mixture[subjects[i]] * PTOptionsAll[i] +  (1- mixture[subjects[i]]) * IGOptionsAll[i]) /temp[subjects[i]] )); 
    }
  }
  '

fit1 <- stan(model_code = stanmodel, data = mydata, 
              iter = 10, chains = 1)

# Get some more samples!
fit2 <- stan(fit = fit1, data = mydata, iter = 1000, chains = 2)
# Extract 'em
samplesMix <- extract(fit1, permuted = TRUE) # return a list of arrays 


# Inspect
print(fit2)

bestParams = as.vector(t(cbind(colMeans(samplesMix$mixture),colMeans(samplesMix$temp))))

 # Get best fitting param
bestParams = c(colMeans(samplesMix$mixture),colMeans(samplesMix$temp))
bestParams = c(colMeans(samplesMix$w1),colMeans(samplesMix$w2))


# bestParams = c()
# for(i in 1:105){
#   bestParams = append(bestParams,c(mean(samplesMix$mixture[,i]),mean(samplesMix$mixIG[,i]),mean(samplesMix$mixPT[,i])))
# }

# bestParams = rep(c(10,.1,20),105)
#  Get log likelihoods of model given best fitting param
lp <- log_prob(fit1, upars = bestParams)


grad_log_prob(fit1, upars = bestParams)




#################################################
########### fit temp by comparison ################
#################################################

mydata <- list(allChoices = allChoices, 
                    # IGOptionsAll = structure(X,.Dim = c(Xlen,N,3)),
                    IGOptionsAll = IGOptionsAll[,2:4],
                    CompType = as.numeric(trialdata[ind,]$comparisontype),
                    subjects = subjectNo,
                    N = N)


stanmodel = '
  data {
    int N;
    int allChoices[N];
    vector[3] IGOptionsAll[N]; # An N dimensional array of 3 vectors 
    int CompType[N]; # An N dimensional array of 3 vectors 
    int subjects[N];
  }

  parameters {
    real<lower=0> temp[105];
    real<lower=0> compTemp[27];
  }


  model {
    temp ~ gamma(1,2);
    compTemp ~ gamma(1,2);

    for (i in 1:N) 
      allChoices[i] ~ categorical(softmax(( IGOptionsAll[i]) / (compTemp[CompType[i]] + temp[subjects[i]] )));  
  }
  '

fit1 <- stan(model_code = stanmodel, data = mydata, 
              iter = 100, chains = 1)
fit2 <- stan(fit = fit1, data = mydata, iter = 1000, chains = 4)



samples <- extract(fit2, permuted = TRUE) # return a list of arrays 

compTemps = colMeans(samples$compTemp)
names(compTemps) = comparisons

par(mar = rep(10, 4))
barplot(compTemps, las = 2)

LL = mean(samples$lp)



# Get best fitting param
paramest = c(colMeans(samples$temp),colMeans(samples$compTemp))
#  Get log likelihoods of model given best fitting param
lp <- log_prob(fit2,paramest)


#################################################
################ Fit Noise  ################
#################################################

mydata <- list(allChoices = allChoices, 
                    # IGOptionsAll = structure(X,.Dim = c(Xlen,N,3)),
                    IGOptionsAll = IGOptionsAll[,2:4],
                    CompType = as.numeric(trialdata[ind,]$comparisontype),
                    subjects = subjectNo,
                    N = N)


stanmodel = '
  data {
    int N;
    int allChoices[N];
    vector[3] IGOptionsAll[N]; # An N dimensional array of 3 vectors 
    int CompType[N]; # An N dimensional array of 3 vectors 
    int subjects[N];
  }

  parameters {
    real<lower=0> temp[105];
    vector[3] noise;
    real mixNoise;
  }


  transformed parameters {
    vector[3] alpha;
    for (o in 1:3) 
      alpha[o] <- 1.0/2.0;
  }


  model {
    temp ~ gamma(1,2);
    noise ~ dirichlet(1.0/2,1.0/2,1.0/2);
    mixNoise ~ normal(0,1);

    for (i in 1:N)
      allChoices[i] ~ categorical(softmax(( IGOptionsAll[i] + mixNoise * noise) / temp[subjects[i]] ));  
  }
  '

fit1 <- stan(model_code = stanmodel, data = mydata, 
              iter = 100, chains = 1)
fit2 <- stan(fit = fit1, data = mydata, iter = 1000, chains = 4)



samples <- extract(fit2, permuted = TRUE) # return a list of arrays 

compTemps = colMeans(samples$compTemp)
names(compTemps) = comparisons

par(mar = rep(10, 4))
barplot(compTemps, las = 2)

LL = mean(samples$lp)



# Get best fitting param
paramest = c(colMeans(samples$temp),colMeans(samples$compTemp))
#  Get log likelihoods of model given best fitting param
lp <- log_prob(fit2,paramest)


