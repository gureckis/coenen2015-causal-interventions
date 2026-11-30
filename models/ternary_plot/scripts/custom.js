

function simplexPlot () {

    w = 105,
    h = w,
    padding = 10,
    nbootstraps = 20;

    // define the scale
    xMax = 1.0;
    xScale = d3.scale
                .linear()
                .domain([0, xMax])
                .range([padding, w-padding]);
    
    yMax = Math.sqrt(1.0);
    yScale = d3.scale
                .linear()
                .domain([0,yMax])
                .range([Math.sqrt(0.75)*h-padding, padding]); 


    framepoints = [ { "x": 0.5,   "y": 1},  { "x": 1,  "y": 0},
                  { "x": 1,  "y": 0}, { "x": 0,  "y": 0},
                  { "x": 0,  "y": 0},  { "x": 0.5, "y": 1},
                  { "x": 0.5,   "y": 1},  { "x": 1,  "y": 0}];  // back again to make the corners pointy

    axis = d3.svg.line()
             .x(function(d) { return xScale(d.x); })
             .y(function(d) { return yScale(d.y); })
             .interpolate("linear");

   // read in the data
    d3.csv("data/FrequenciesAndPrediction.csv", function(data) {
      data.forEach(function(d) {
        sum = parseInt(d.N1)+parseInt(d.N2)+parseInt(d.N3);
        console.log(sum);
        d.problem = +d.problem;
        d.N1 = +d.N1;
        d.N2 = +d.N2;
        d.N3 = +d.N3;
        d.F1 = +d.N1/sum;
        d.F2 = +d.N2/sum;
        d.F3 = +d.N3/sum;
        d.P1 = +d.P1;
        d.P2 = +d.P2;
        d.P3 = +d.P3;
      });
      console.log(data);
      setup(data);
    });

    function linearize(array) {
      newarray = [];
      for(j=0; j<array.length;j++) {
        for(i=1; i<= array[j]; i++) {
          newarray.push(j);
        }
      }
      return newarray;
    }

    function bootstrap(weightedarray) {
      sample = [0,0,0];
      for(i=0; i<70; i++) {
        index = Math.floor(Math.random() * weightedarray.length);
        sample[weightedarray[index]]+=1;
      }

      // normalize
      sum = d3.sum(sample);
      for(i=0;i<sample.length;i++) { sample[i] = sample[i]/sum; }
      return sample;
    }

    function setup(dataPoints) {

        // defining the canvas
        canvas = d3.selectAll(".remark-slide")
                .filter(function(d,i) { return this.style.display == "table"; })
                .select(".remark-slide-content")
                .append("center");

        plots = canvas.selectAll(".triangle")
              .data(dataPoints)
              .enter()
              .append("svg")
              .attr("class","triangle")
              .attr("width",w)
              .attr("height",h)
              .attr("align","center");

        plots.append("g")
              .append("path")
              .attr("d", axis(framepoints))
              .attr("stroke","black")
              .attr("stroke-width", "0.1em")
              .attr("fill", "white")
              .on("mouseover", function (d,i) {
                  console.log("touching item ", i);
              });  // names svg and draws triangle
        
        // do the bootstrap here
        plots.each( function(d,i) { 

              weightedarray = [d.N1,d.N2,d.N3];
              /* instead of modeling samples here mabe 
                  better to load from a file */
              samples = [];
              for (i=0; i<nbootstraps; i++) {
                samples.push(bootstrap(linearize(weightedarray)));
              }
              //console.log(samples);
              d3.select(this)
                .selectAll(".bootstrap")
                .data(samples)
                .enter()
                .append("circle")
                .attr("class","bootstrap")
                .attr("fill", "steelblue")
                .attr("opacity","0.1")
                .attr("cx",function(d) { 
                  y = d[1]*Math.sqrt(3.0)/2.0;
                  x = (y/Math.sqrt(3.0)) + d[2]/Math.max(d[0]+d[2],.0000000001) * (1.0- (2.0*y/Math.sqrt(3.0)))
                  return xScale(x); 
                })
                .attr("cy",function(d) { 
                  y = d[1];
                  return yScale(y); 
                })
                .attr("r",2);
                //console.log(samples);
        });    

         // do the model simulation here
        plots.each( function(d,i) { 

              weightedarray = [d.N1+Math.floor(Math.random()*50),
                              d.N2+Math.floor(Math.random()*50),
                              d.N3+Math.floor(Math.random()*50)];
              /* instead of modeling samples here mabe 
                  better to load from a file */
              samples = [];
              for (i=0; i<nbootstraps; i++) {
                samples.push(bootstrap(linearize(weightedarray)));
              }
              console.log(weightedarray);
              d3.select(this)
                .selectAll(".simulated")
                .data(samples)
                .enter()
                .append("circle")
                .attr("class","simulated")
                .attr("fill", "red")
                .attr("opacity","0.1")
                .attr("cx",function(d) { 
                  y = d[1]*Math.sqrt(3.0)/2.0;
                  x = (y/Math.sqrt(3.0)) + d[2]/Math.max(d[0]+d[2],.0000000001) * (1.0- (2.0*y/Math.sqrt(3.0)))
                  return xScale(x); 
                })
                .attr("cy",function(d) { 
                  y = d[1];
                  return yScale(y); 
                })
                .attr("r",2);
                //console.log(samples);
        });         

        plots.append("circle")
              .attr("class","empiricalData")
              .attr("fill", "white")
              .attr("stroke", "black")
              .attr("width", "0.01em")
              .attr("cx",function(d) { 
                y = d.F2*Math.sqrt(3.0)/2.0;
                x = (y/Math.sqrt(3.0)) + d.F3/Math.max(d.F1+d.F3,0.0000000001) * (1.0- (2.0*y/Math.sqrt(3.0)));
                return xScale(x); 
              })
              .attr("cy",function(d) { 
                y = d.F2;//*Math.sqrt(3.0)/2.0;
                return yScale(y); 
              })
              .attr("r",3);

        plots.append("text")
            .attr("dy","2.0em")
            .attr("dx","1.8em")
            .style("text-anchor","left")
            .text(function (d) {return d.problem;});

    }
}
