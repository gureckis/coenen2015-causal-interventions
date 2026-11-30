setwd("/Users/annacoenen/Dropbox/NYU/ActiveCausalLearning - GIT/exp 3/Data")


mixture  = read.csv("mixture.csv")
mixture$mixture[mixture$mixture<=0] = 0
mixture$mixture[mixture$mixture>=1] = .999

plot = ggplot(mixture,aes(x=mixture)) + xlim(0, 1) + theme_bw()
plot + geom_histogram(colour = "black", fill = "white", binwidth = 0.1) + xlab('Theta') + ylab("Frequency")



plot + xlim(0, 1.5) 
scale_x_discrete(name="theta") + scale_y_continuous(name="Frequency")
