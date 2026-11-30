library(ggplot2)
library(plyr)

samples0 = read.csv("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data/samples0.csv")
samples1 = read.csv("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 4/Data1/samples.csv")
samples2 = read.csv("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 4/Data2/samples.csv")


mixture1 = read.csv("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 4/Data1/mixture.csv")
mixture2 = read.csv("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 4/Data2/mixture.csv")
temp1 = read.csv("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 4/Data1/temp.csv")
temp2 = read.csv("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 4/Data2/temp.csv")


mixture1$condition = "PTS-"
mixture2$condition = "PTS="



MLDataboth = rbind(mixture2,mixture1)
MLDataboth$temp = c(temp2$temp,temp1$temp)
MLDataboth$temp[MLDataboth$temp>3] = 3

ggplot(data = MLDataboth, aes(x = mixture, y = temp)) + geom_jitter( position = position_jitter(width = .03)) + facet_wrap( ~ condition) + scale_y_continuous(limits = c(0, 3.03)) + scale_x_continuous(limits = c(-.05, 1.05)) + geom_smooth(method="lm", fill=NA,color="black") + theme_classic()

ggplot(data = MLDataboth, aes(x = mixture)) + geom_histogram(colour = "black", fill = "white",aes(y = (..count..)/sum(..count..))) + facet_wrap( ~ condition, nrow=1) +scale_x_continuous(limits = c(0, 1.1)) + scale_y_continuous(name="Frequency", labels = percent)+ theme_classic()




# Plot histogram of three sets of samples of mu

Twosamples <- data.frame(data = c(samples0$mu,samples2$mu, samples1$mu), Experiment = factor(rep(c('Exp 1','Exp 2 - PTS=','Exp 2 - PTS-'),each = length(samples1$mu))))




# Get bins for histograms
breakpoints = seq(0.0,1,.02)
binData = ddply(Twosamples, .(Experiment), summarise, 
  counts = (hist(data, breaks =breakpoints, plot = FALSE)$density),
  bins = (hist(data, breaks = breakpoints, plot = FALSE)$breaks[-seq_len(1)])
 )
binData$counts = binData$counts/(sum(binData$counts)/3)
# binData$cond = factor(binData$cond,levels = c('4s', '8s','1min','Exp. 1'))
ggplot(binData, aes(x =bins,y=counts* 100,fill = Experiment)) + geom_line(aes(linetype=Experiment),size=.7) +scale_y_continuous( name = "% Samples") + scale_x_continuous(limits = c(0, 1)) +theme_classic() 



# aes(y=(..density..)*.05),
hist = ggplot(Twosamples, aes(x = data, fill = Experiment)) + geom_histogram(  aes(y=(..density..)*.02),position="dodge",alpha = 1,color = "black",binwidth = .02) + scale_x_continuous(name="mu") + scale_y_continuous(name="% Samples", labels = percent) 
hist + theme_bw()+ theme(panel.grid.major = element_blank(),
    panel.grid.minor = element_blank()) + scale_fill_manual(values=c('black','azure4','white'))



# Plot hist gram of difference in mu and find 95 HDI
difMuSamples = sample(samples1$mu) - sample(samples2$mu)
difMuSamples

hist = ggplot(data.frame(difMuSamples),aes(x=difMuSamples)) + xlim(-..05, .5) + theme_bw() + theme(
  panel.grid.major = element_blank(),
    panel.grid.minor = element_blank())
hist + geom_histogram(colour = "black", fill = "white",binwidth = .02,aes(y=(..density..)*.02)) + ylab("Frequency") + scale_y_continuous(name="% Samples", labels = percent)


difMuSamples = sort( difMuSamples )

cutoff = length(difMuSamples) * 0.05
difMuSamples[cutoff]
difMuSamples[length(difMuSamples)-cutoff]
