setwd("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp5/Data")
# setwd("/Users/gureckisadmin/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")


library(ggplot2)
library(scales)
library(rstan)
library(inline) 
library(Rcpp)
set_cppo("fast")  # for best running speed




AllData = read.csv("AllData.csv", header=TRUE)

choiceData = AllData$choices + 1
allSubjects = AllData$subjectno + 1

IGOptionsAll = AllData[,c("N1","N2","N3")]
IGOptionsAll = as.matrix(IGOptionsAll)

PTOptionsAll = AllData[,c("N1PTS","N2PTS","N3PTS")]
PTOptionsAll = as.matrix(PTOptionsAll)

# Get Samples from experiment 1
samples0 = read.csv("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data/SamplesAllComps.csv")




conditions = c(4000,8000,60000)
Samples = list()

for(i in 1:length(conditions)){
  cond = conditions[i]
  ind  =  AllData$condition == cond

  allChoices = choiceData[ind]
  subjectNo = allSubjects[ind]
  IGOptions = IGOptionsAll[ind,]
  PTOptions = PTOptionsAll[ind,]

  N = length(allChoices)


  numsubjects = length(unique(subjectNo))
  subjectNo = as.factor(subjectNo)
  levels(subjectNo) = 1:length(subjectNo)


  #################################################
  ####### IG and PT: Mixture ######
  #################################################
  mydata <- list(allChoices = allChoices, 
                      # IGOptionsAll = structure(X,.Dim = c(Xlen,N,3)),
                      IGOptionsAll = IGOptions,
                      PTOptionsAll = PTOptions,
                      subjects = as.numeric(subjectNo),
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
      mu ~ beta(1,1);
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
  fit2 <- stan(fit = fit1, data = mydata, iter = 1000, chains = 1)

  # Get some more samples!
  Samples[i] <- list(extract(fit2, permuted = TRUE)$mu) # return a list of arrays 

}




mus4s = data.frame(mu = unlist(Samples[1]))
mus8s = data.frame(mu = unlist(Samples[2]))
mus1m = data.frame(mu = unlist(Samples[3]))
musExp1 = data.frame(mu = samples0$mu)

mus4s$cond = '4s'
mus8s$cond = '8s'
mus1m$cond = '1m'
musExp1$cond = 'Exp. 1'
bothsamples <- rbind(mus4s, mus8s,mus1m,musExp1)

ggplot(bothsamples, aes(mu, fill = cond)) + geom_density(alpha = 0.2)



