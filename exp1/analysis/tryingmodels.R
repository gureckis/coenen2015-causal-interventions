setwd("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")
setwd("/Users/gureckisadmin/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")


Modeldata = read.csv("allChoices.csv",header=TRUE)
allChoices = Modeldata$choices +1
subjectNo = Modeldata$subjects +1


numsubjects = max(subjectNo)
subjectNo = as.numeric(factor(subjectNo,labels = 1:numsubjects))


IGOptionsAll = read.csv("IGOptionsAll.csv")
IGOptionsAll = as.matrix(IGOptionsAll)

# LCOptionsAll = read.csv("LCOptionsAll.csv")
# LCOptionsAll = as.matrix(LCOptionsAll)
PTOptionsAll = read.csv("PTOptionsAll.csv")
PTOptionsAll = as.matrix(PTOptionsAll)

# # subjectNo = read.csv("subjectNo.csv", header = TRUE)
# subjectNo = read.csv("subjectNo.csv", header = TRUE)$X0
# # subjectNo = subjectNo$subject +1
# subjectNo = subjectNo +1

# exp2Comps = levels(read.csv('/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 4/Data1/trials.csv')$comparisontype)[c(2:21)]

ind  = trialdata$comparisontype %in% exp2Comps
allChoices = allChoices[ind]
subjectNo = subjectNo[ind]
IGOptionsAll = IGOptionsAll[ind,]
PTOptionsAll = PTOptionsAll[ind,]


N = length(allChoices)


library(ggplot2)
library(scales)
library(rstan)
library(inline) 
library(Rcpp)
set_cppo("fast")  # for best running speed
# set_cppo('debug') # make debug easier





################################################
### Single Model with single tau ##
#################################################

mydata <- list(allChoices = allChoices, 
                    # IGOptionsAll = structure(X,.Dim = c(Xlen,N,3)),
                    ModelOptions = IGOptionsAll[,2:4],
                    subjects = subjectNo,
                    N = N)

stanmodel = '
  data {
    int N;
    int allChoices[N];
    vector[3] ModelOptions[N]; # An N dimensional array of 3 vectors 
    int subjects[N];
  }

  parameters {
    real<lower=0> temp;

  }


  model {

    temp ~ gamma(1,.1);

    for (i in 1:N) 
      allChoices[i] ~ categorical(softmax( ModelOptions[i]/temp )); 
  }
  '

 # Initialize model
mymodel <- stan(model_code = stanmodel, data = mydata, 
              iter = 1000, chains = 1)
print(mymodel)
# Get some more samples!
mymodel2 <- stan(fit = mymodel, data = mydata, iter = 1000, chains = 2)
samples <- extract(mymodel2, permuted = TRUE) # return a list of arrays 


#################################################
### Single Model with tau for each participant ##
#################################################

mydata <- list(allChoices = allChoices, 
                    # IGOptionsAll = structure(X,.Dim = c(Xlen,N,3)),
                    ModelOptions = IGOptionsAll[,2:4],
                    subjects = subjectNo,
                    N = N)

stanmodel = '
  data {
    int N;
    int allChoices[N];
    vector[3] ModelOptions[N]; # An N dimensional array of 3 vectors 
    int subjects[N];
  }

  parameters {
    real<lower=0> temp[105];
    real<lower=0> shape;
    real<lower=0> rate;
  }


  model {
    shape~ gamma(1,.1);
    rate~ gamma(1,.1);
    temp ~ gamma(shape,rate);

    for (i in 1:N) 
      allChoices[i] ~ categorical(softmax( ModelOptions[i]/temp[subjects[i]] )); 
  }
  '

 # Initialize model
mymodel <- stan(model_code = stanmodel, data = mydata, 
              iter = 1000, chains = 1)
print(mymodel)
# Get some more samples!
mymodel2 <- stan(fit = mymodel, data = mydata, iter = 1000, chains = 2)
samples <- extract(mymodel2, permuted = TRUE) # return a list of arrays 

write.csv(samples$temp,"tauIG.csv")




# #################################################
# ####### IG and PT only: Weighted combo ######
# #################################################


# stanmodel = '
#   data {
#     int N;
#     int allChoices[N];
#     vector[3] IGOptionsAll[N]; # An N dimensional array of 3 vectors 
#       vector[3] PTOptionsAll[N]; # An N dimensional array of 3 vectors 
#       int subjects[N];
#   }

#   parameters {
#     real<lower=0,upper=1> mixture[45];
#     real<lower=0> temp[45];
#   }

#   model {
#     real weightIG;
#     real weightPTS;

#     temp ~ gamma(1,.1);
#     mixture ~ uniform(0,1);

#     for (i in 1:N) {

#       weightIG <- mixture[subjects[i]] * 1.0;
#       weightPTS <- (1.0-mixture[subjects[i]]);
#       allChoices[i] ~ categorical(softmax(  (weightPTS * PTOptionsAll[i] + weightIG * IGOptionsAll[i]) /temp[subjects[i]] )); 
#     }
#   }
#   '

# fit1 <- stan(model_code = stanmodel, data = mydata, 
#               iter = 500, chains = 1)

# # Get some more samples!
# fit2 <- stan(fit = fit1, data = mydata, iter = 1000, chains = 2)
# # Extract 'em
# samplesMix <- extract(fit1, permuted = TRUE) # return a list of arrays 

# # Get paramterers and compare
# relWeight = colMeans(samplesNoMix$mixIG)/(colMeans(samplesNoMix$mixIG)  + colMeans(samplesNoMix$mmixP))
# rmix = colMeans(samplesMix$mixture)
# pymix = read.csv("mixture.csv", header =FALSE)$V2

#  plot(relWeight,rmix)



#################################################
####### IG and PT: Mixture ######
#################################################
mydata <- list(allChoices = allChoices, 
                    # IGOptionsAll = structure(X,.Dim = c(Xlen,N,3)),
                    IGOptionsAll = IGOptionsAll[,2:4],
                    PTOptionsAll = PTOptionsAll[,2:4],
                    subjects = subjectNo,
                    N = N,
                    Nsubjects = numsubjects)

stanmodel = '
  data {
    int N;
    int Nsubjects;
    int allChoices[N];
    vector[3] IGOptionsAll[N]; # An N dimensional array of 3 vectors 
      vector[3] PTOptionsAll[N]; # An N dimensional array of 3 vectors 
      int subjects[N];
  }

  parameters {
    real<lower=0,upper=1> mixture[Nsubjects];
    real<lower=0> temp[Nsubjects];
    real<lower=0> shape;
    real<lower=0> rate;
    real<lower=0, upper=1> mu;
    real<lower=0> kappa;
  }

  model {
    real weightIG;
    real weightPTS;

    # Individual level parameters
    mixture ~ beta(mu*kappa,(1-mu)* kappa);
    temp ~ gamma(shape,rate);

    # Hyperparameters
    shape ~ gamma(1,.1);
    rate ~ gamma(1,.1);
    mu ~ beta(0,1);
    kappa ~ gamma(1,.1);

    for (i in 1:N) {

      weightIG <- mixture[subjects[i]] * 1.0;
      weightPTS <- (1-mixture[subjects[i]]);
      allChoices[i] ~ categorical(softmax(  (weightPTS * PTOptionsAll[i] + weightIG * IGOptionsAll[i]) /temp[subjects[i]] )); 
    }
  }
  '

fit1 <- stan(model_code = stanmodel, data = mydata, 
              iter = 500, chains = 1)

# Get some more samples!
fit2 <- stan(fit = fit1, data = mydata, iter = 10000, chains = 2)
# Extract 'em
samplesMix <- extract(fit2, permuted = TRUE) # return a list of arrays 
write.csv(samplesMix$mixture,"thetaSamples.csv")
write.csv(samplesMix$temp,"tauSamples.csv")


# Get paramterers and compare
relWeight = colMeans(samplesNoMix$mixIG)/(colMeans(samplesNoMix$mixIG)  + colMeans(samplesNoMix$mmixP))
rmix = colMeans(samplesMix$mixture)
pymix = read.csv("mixture.csv", header =FALSE)$V2

 plot(relWeight,rmix)

# Plot beta distribution of mixture
 

mu = 0.5
kappa = 2.5

x <- seq(0, 1, length=100)
y = dbeta(x,mu*kappa,(1-mu)*kappa)
hist(colMeans(samplesMix$mixture),breaks=20)
lines(x,y*9)

shape = 2.4
rate = 11.0
x <- seq(0, 1, length=100)
y = dgamma(x,shape,rate = rate)
hist(colMeans(samplesMix$temp))
lines(x,y*9)




# #################################################
# ####### IG and PT only: Mixture Coin Flip ######
# #################################################
# mydata <- list(allChoices = allChoices, 
#                     # IGOptionsAll = structure(X,.Dim = c(Xlen,N,3)),
#                     IGOptionsAll = IGOptionsAll[,2:4],
#                     PTOptionsAll = PTOptionsAll[,2:4],
#                     subjects = subjectNo,
#                     N = N)

# stanmodel = '
#   data {
#     int N;
#     int allChoices[N];
#     vector[3] IGOptionsAll[N]; # An N dimensional array of 3 vectors 
#       vector[3] PTOptionsAll[N]; # An N dimensional array of 3 vectors 
#       int subjects[N];
#   }

#   parameters {
#     real<lower=0,upper=1> mixture[105];
#     real<lower=0> tempIG[105];
#     real<lower=0> tempPTS[105];
#     real<lower=0> shape;
#     real<lower=0> rate;
#     real<lower=0, upper=1> mu;
#     real<lower=0> kappa;
#   }

#   model {
#     # Helper variables (NOT parameters)
#     real weightIG;
#     real weightPTS;
#     int choice;

#     # Priors: Individual level parameters
#     mixture ~ gamma(mu*kappa,(1-mu)* kappa);
#     tempIG ~ gamma(shape,rate);
#     tempPTS ~ gamma(shape,rate);

#     # Priors: Hyperparameters
#     shape ~ gamma(1,.1);
#     rate ~ gamma(1,.1);
#     mu ~ beta(1,1);
#     kappa ~ gamma(1,.1);

#     for (i in 1:N) {
#       choice ~ bernoulli(mixture[subjects[i]]);
#       weightIG <- choice;
#       weightPTS <- (1-choice);
#       allChoices[i] ~ categorical(softmax(  (weightPTS * PTOptionsAll[i] + weightIG * IGOptionsAll[i]) /(weightIG * tempIG[subjects[i]] + weightPTS * tempPTS[subjects[i]] ))); 
#     }
#   }
#   '

# fit1 <- stan(model_code = stanmodel, data = mydata, 
#               iter = 500, chains = 1)

# # Get some more samples!
# fit2 <- stan(fit = fit1, data = mydata, iter = 1000, chains = 2)
# # Extract 'em
# samplesMix <- extract(fit2, permuted = TRUE) # return a list of arrays 




