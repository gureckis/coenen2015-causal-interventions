// Set up initial global variables

/* To Do


Add warnings as time runs out [DONE - may still need some work, css is kinda a hack job for now]
    I've offset warnings slightly so the line up with timer animation
    Warning needs to go away when "Finished Testing" button is clicked
Fix timer animation [DONE - may want to flatten top? pretty sure this is doable if desired...]
Fix bonus calculation [DONE]
    [NOTE - line 982-ish] this is calculating time elapsed when something other than subject is finished testing
        can be fixed after extra interventions are disabled to just calculate at time of intervention
    Should max at $1
    Should float to 2 decimals
Remove reset button entirely [DONE]
Disable interventions beyond first [DONE]
    With reset button disabled, should be trivial. [DONE ANYWAY]
Automatically move past hypothesis prompt after 1-2s [DONE]
    Remove next button from footer [DONE]
Disable interventions after 10s [UP NEXT]
    Interventions now disabled after duration
        Should subsequent clicks maybe throw a little "Too bad!"/"Tough luck!" note in the warning box?

    IF subject made no intervention in 10s
        Display "Next" button that moves immediately to next trial
            SKIP bonus & slider!
    IF intervention
        Stop timer and warnings [DONE]
        Display 'Finished Testing' button to move to bonus screen [DONE]

[NOTES] ALL buttons value="continue"

NEW: ~line 930, 'data' is causing 'uncaught reference error' after update to psiturk 1.0.14 [ANNA: is this still happening? Or was this the old bug?]




*/
var data1 = [nodeNames1[0], nodeNames1[1], nodeNames1[2],nodeNames1[3],'noNode'],
    data2 = [nodeNames2[0], nodeNames2[1], nodeNames2[2],'noNode','noNode'],
    currentblock = 1,
    datastring = "Active Causal Learning\n",
    paidTrials = 10,
    noTrainingtrials = 10,
    noNonPaidTrials = 2,
    phase = 'training',
    exphypotheses = [],
    fixedPayment =2,
    maxPayment = 1,
    paradigm = 'onoff',
    payoffs = [],
    colors = ["#993333","#339999"],
    nodeNames = nodeNames1,
    states = states1,
    numFourNodes = 0
    fournodeGraphs = 11,
    orders = [[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]],
    maxDelay = [8000,60000,4000][counterbalance];


// Initalize psiturk object
var psiTurk = PsiTurk(uniqueId, adServerLoc);

var pages = [
    "paymentPage.html",
    "postquestionnaire.html",
    "debriefing.html",
    "thanks.html",
    "Wason.html",
    "task-1.html"
];



var images = [
    "static/images/mainboard.svg",
    "static/images/plainchip.png",
    "static/images/multiplechips.png",
    "static/images/dragexample.png",
    "static/images/updatedchip.png",
    "static/images/training.svg",
    "static/images/factoryexplosion.svg",
    "static/images/hands.png",
    "static/images/chipwithstatus.png",
    "static/images/noisyOr.png"
];

psiTurk.preloadPages(pages);

psiTurk.preloadImages(images);

// Loading images can take a long time, so show this before.
$(window).ready( function(){
    $('body').html('<p>Please wait while content is being loaded...');
});

// turn 'states' sub-array into strings so index for current state can be retrieved (haven't found a better solution yet)	
for (s = 0;s<=states1.length-1;s++) {
    states1[s] = JSON.stringify(states1[s]);
};
for (s = 0;s<=states2.length-1;s++) {
    states2[s] = JSON.stringify(states2[s]);
};


// Record delay condition
var trialvals = [uniqueId,maxDelay,'delay',maxDelay];
psiTurk.recordTrialData( trialvals );
psiTurk.saveData()


/*************************
* Some General Functions *
**************************/
//  Sort some array in the order of a given index
function sortBy(thisarray,index) {
    var newarray = [];
    for (i = 0; i<=index.length-1;i++) {
        newarray.push(thisarray[index[i]])
    }
    return newarray;
}


function randOrd(){
    return (Math.round(Math.random())-0.5);
}

function fisherYates ( myArray ) {
  var i = myArray.length, j, tempi, tempj;
  if ( i == 0 ) return false;
  while ( --i ) {
     j = Math.floor( Math.random() * ( i + 1 ) );
     tempi = myArray[i];
     tempj = myArray[j];
     myArray[i] = tempj;
     myArray[j] = tempi;
   }
}

function draw_arrow(thissvg,x1,y1,x2,y2){
    var adjustEdgeLength = function(numbers, scale) {
        var i = 0,
            max = numbers.length,
            scaled = [];
                                                
        for (i; i < max; i += 1) {
            scaled.push(numbers[i]*scale);
        }
                                                
        return scaled;
    };
    var offset1 = 120, // length to subtract from end of arrow: approximate radius of circles plus length of arrowhead
        offset2 = 51, // length to subtract from start of arrow: approximate radius of circles
        distance = Math.sqrt(Math.pow(x2-x1,2) + Math.pow(y2-y1,2)), // Distance between circle centers
        edgeCoordinates = [x2 - x1, y2 - y1],
        scale1 = offset1/distance, // Adjust scale
        scale2 = offset2/distance, // Adjust scale
        edgeAdjusted1 = adjustEdgeLength(edgeCoordinates, scale1),
        edgeAdjusted2 = adjustEdgeLength(edgeCoordinates, scale2),
        // Only adjust tip of the arrow for current purposes
        x2 = x2 - edgeAdjusted1[0],
        y2 = y2 - edgeAdjusted1[1],
        x1 = x1 + edgeAdjusted2[0],
        y1 = y1 + edgeAdjusted2[1];

    thissvg.append("svg:defs").append("svg:marker")
        .attr("id","Triangle")
        .attr("viewBox", "0 -5 10 10")   
        .attr("refX","0")
        .attr("refY","0")
        .style("fill", "#333399")
        .attr("markerWidth","5px")
        .attr("markerHeight","7px")
        .attr("orient","auto")
        .append("svg:path")
        .attr("d","M0,-5L10,0L0,5");        
    thissvg.append("svg:line")
        .attr("x1", x1)
        .attr("y1", y1)
        .attr("x2", x2)
        .attr("y2", y2)
        .attr("marker-end","url(#Triangle)")
        .style("stroke", "#333399")
        .style("stroke-width",15);
}



function colorToHex(color) {
    if (color.substr(0, 1) === '#') {
        return color;
    }
    var digits = /(.*?)rgb\((\d+), (\d+), (\d+)\)/.exec(color);
    
    var red = parseInt(digits[2]);
    var green = parseInt(digits[3]);
    var blue = parseInt(digits[4]);
    
    var rgb = blue | (green << 8) | (red << 16);
    return digits[1] + '#' + rgb.toString(16);
};



function insert_hidden_into_form(findex, name, value ) {
    var form = document.forms[findex];
    var hiddenField = document.createElement('input');
    hiddenField.setAttribute('type', 'hidden');
    hiddenField.setAttribute('name', name);
    hiddenField.setAttribute('value', value );
    form.appendChild( hiddenField );
}


/************************
* CODE FOR INSTRUCTIONS *
************************/

var Instructions = function( screens ) {
    // initialization
    var that = this,
        currentscreen = "",
        timestamp,
        pages = {}; 


    // load pages of instructions
    for( i=0; i<screens.length; i++) {
        pagename = screens[i];
        $.ajax({ 
            url: pagename + ".html",
            success: function(pagename){ return function(page){ pages[pagename] = page; }; }(pagename),
            async: false
        });
 
    }




    this.recordTrial = function() {
        var rt = (new Date().getTime()) - timestamp;
        var trialvals = [uniqueId,maxDelay,'instructions',currentscreen,rt];
        psiTurk.recordTrialData( trialvals );
        psiTurk.saveData()
    };

    // Record instruction quicz
    this.recordCheck = function( errors ) {
    var trialvals = [uniqueId,
                 maxDelay,
                 'trainingCheck', errors];
    datastring = datastring.concat( trialvals, "\n" ); 
};

    this.checkinstructions = function() {
        instrdiv = $('#instructions');
        $('#continue').unbind('click');
        var checker = function() {
            var errors = [];
            console.log('checker')
            
           
            if ($('#direction option:selected').val() != "1") { 
                errors.push("direction");
            };
            if ($('#changeeffect option:selected').val() != "1") {
                errors.push("changeeffect");
            };
            if ($('#noisyor option:selected').val() != "1") {
                errors.push("noisyor");
            };
            if ($('#noeffect option:selected').val() != "4") {
                errors.push("noeffect");
            };
            if ($('#paymentbase option:selected').val() != "0") {
                errors.push("paymentbase");
            };
            if ($('#bonussize option:selected').val() != "2") {
                errors.push("bonussize");
            };
            that.recordCheck( errors );
            if (errors.length == 0) {
                    that.nextForm();
                }
            else {
                $('#continue').hide();
                for(var i=0; i<errors.length; i++) {
                    $('#'+errors[i]).css("border","2px solid red");
                };
                instrdiv.css("color","red");
                instrdiv.html("Looks like you answered some questions incorrectly (highlighted in red). Please review them and click the \"Repeat\" button at the bottom to do see the instructions again.");
            };
        };
        $('#startover').on('click', function() { 
            var instructObject = new Instructions(['instruct-1','instruct-2', 'instruct-3', 'instruct-4','instruct-5','instruct-6','instruct-7','instruct-8','instruct-9','instruct-10','instruct-11','instruct-12','instruct-13','instructCheck','instruct-14','instruct-15']);
            });
        $('#continue').on('click', function() { checker(); });
    }


    
    this.nextForm = function () {
        if (screens.length==0) {
            finish();
        }
        else 
        {
            var next = screens.splice(0, 1)[0];
            currentscreen = next;
            $('body').html( pages[next] );

            if ( next != 'instructCheck' && next !== 'instruct-11') {
                $('.login-form .footer .button').hide();
                setTimeout(function() {
                    $('.login-form .footer .button').show();
                },1000);
            }

            if ($("#seconds").length > 0){
                $("#seconds").html(maxDelay/1000+ " seconds");
            } 

            timestamp = new Date().getTime();
            $('.login-form .footer .button').click(function() {
                that.recordTrial();
                that.nextForm();            
            });

            // Show quiz 
            if ( next == 'instructCheck' ) that.checkinstructions();
        }
    };

    var finish = function() {
        psiTurk.finishInstructions();
        var task = FullTask('.task',condition);
    }

    // Start:
    this.nextForm();
};



/************************
* CODE FOR CIRCUIT BOARD *
************************/

var CircuitBoard = function( canvas, filename, graph ) {
    // Initialize
    var that = this;


    // Load board and returns callback
    this.onLoad = function (callback) {
    // append svg file from filename to canvas div
        d3.xml(filename, "image/svg+xml", function( xml ) {
            var node = document.importNode(xml.documentElement, true);
            $(canvas).append(node); 

            // Initialize ciruit board variables
            that.board = d3.selectAll(canvas).select("svg");
            that.hourglass = that.board.selectAll("#hourglass"); // #status --> #hourglass
            callback();
        });
    }


    // Resize the board svg
    this.resize = function(width,height) {
        that.board
            .attr("width",width)
            .attr("height",height);
    }

    // Hide statusbar --> hourglass 
    this.boardOnly = function(){
        // console.log('board only')
        that.board.select("#hourglass") // #statusbar --> #hourglass
            .style("display","none");
        that.board.selectAll(".visible")
            .style("fill","none")
    }


    // Draw nodes on the svg. Group of nodes must have '#node' ID
    // 'CircleOrder' contains ordered array of nodenames ("node1":N, or "noNode")
    this.drawCircles = function( circleOrder ) {
        // console.log("drawing circles");
        that.board.select("#nodes")
            .selectAll("circle") // Change to datatype of node if necessary (e.g. 'rect' or 'path')
            .data(circleOrder)
            .attr("class", function(d,i){
                if (d != 'noNode') {
                    return "visible";
                } else {
                    return "hidden";
                };         
            });
        // draws the visible circles
        that.board.selectAll(".visible")
            .style("fill", colors[0])
            .attr("id",function(d){ return d; });

        that.board.selectAll(".hidden")
            .style("stroke", "none");
        // Note: I was going to move this into the initialization part, BUT weirdly that caused the whole svg to be inserted way too far right on the page. No idea why!
        that.strokecolor = that.board.select("#nodes").select("#N1").style("stroke");
    }

    // Turn on clicked node and start intervention result
    this.enableClicking = function( doAfterInt ) {
        that.board.selectAll(".visible").on("click",function(d,i) {
            var that2 = this;
            that.doIntervention(that2,colors[1],doAfterInt); 
        })
    }

    // Intervention when overlap has been found
    this.doIntervention = function(that2, intervention, callback ){
         // Disable Clicking
        that.board.selectAll(".visible")
            .on("click",function(){});

         //  Get ID of node that was intervened on 
        var changedNode = d3.select(that2).data();
        // get current state of graph (before intervention)
        var currentState = [];
        var positions = []
        that.board.selectAll(".visible").each(function(d, i){
            ind = nodeNames.indexOf(d);
            currentState[ind] = colorToHex(d3.select(this).style('fill'));
            
            if (d == changedNode) {
                positions[ind] = [-500, -500];  // put these dots WAY off the canvas.  could be a problem
            } else {
                // get the x, y coordinate
                positions[ind] = [parseInt(d3.select(this).attr("cx")), parseInt(d3.select(this).attr("cy"))];
            }
        });
        //  Because a simple two node network is used, two imaginative nodes are added to the current state
        if (phase == 'training'){ currentState.push(colors[0],colors[0])};


        // Change color of intervened node straight away
        d3.select(that2).style("fill", intervention);

        // Indicate intervention with black outline
        that.board.selectAll(".visible").style("stroke", that.strokecolor); // delete previous
        d3.select(that2).style("stroke", "black");

         // Get new state probabilities based on current state: 
        var indCurrentState = $.inArray(JSON.stringify(currentState),states);
        var probNewGraphs = likelihoods[graph][changedNode][intervention][indCurrentState];

         // Draw new state according to probabilities
        var rand = Math.random();
        var newState = [];
        for (ind=0;ind<=(probNewGraphs.length-1);ind++){
            var lowerProb = 0;
            var higherProb = 0;
            for (p =0;p<=(probNewGraphs.length-1);p++){
                if(p<ind)
                {
                    lowerProb = lowerProb + probNewGraphs[p];
                }
                if(p>ind)
                {
                    higherProb = higherProb + probNewGraphs[p];
                }
            }
            if ((rand <= (1-higherProb)) && (rand>=lowerProb))
            {
                var newState = JSON.parse(states[ind]); 
            }
        } 

        // turn all others black
        that.board.selectAll(".visible")
            .style("fill", "white");
        d3.select(that2).style("fill", intervention);

        setTimeout( 
            function(){  // delay before updating states
                that.board.selectAll(".visible").each(function(d, i){
                    ind = nodeNames.indexOf(d);
                    d3.select(this).style('fill',newState[ind])
                });

                // Make important variables available for saving, etc.
                that.intervention = intervention;
                that.changedNode = changedNode;
                that.newState = newState;
                callback(); // Call back that intervention is over!
         },500);

        // add circles for state update animation
        var rings = that.board.selectAll("rings")
            .data(positions);

        rings.enter().append("circle")
            .attr("cx", function(d) { return d[0]; })
            .attr("cy", function(d) { return d[1]; })
            .attr("r", 20)
            .attr("class","rings")
            .style("fill", "none")
            .style("stroke", "#f4f4f4")
            .style("stroke-width", 10)
            .style("opacity","1.0");


        rings.transition()
            .duration(500)
            .ease("in")
            .attr("r","91")
            .style("opacity","0.0");
    }

    // Sets status in accordance with current trial --> 
    /* for timer, I don't need this to respond to clicks on the circuit board; I only need timer to stop
    when a schema is selected */


    /* this.setStatus = function(currenttrial) {
        if (currenttrial == 1)
        {
            this.statusheight = that.statusbar.attr("height");
            this.statusy = that.statusbar.attr("y");
        }
        else { 
            that.statusbar
                .attr("height", function(){
                    return ((trials-(currenttrial-1))*that.statusheight/trials+"px")
                })
                .attr("y",function(){
                    return (parseInt(that.statusy) + (currenttrial-1)*that.statusheight/trials)
                });
        }
    } */


    // Draw Circuit diagram of this graph (arrows for connected nodes)
    this.drawDiagram = function() {
        var connections = parents[graphs.indexOf(graph)];
        that.board.selectAll(".visible").each(function(d,i){
            var child = d;
            var parentNodes = connections[child];
            var childx =  parseInt((d3.select(this).attr("cx")));
            var childy = parseInt((d3.select(this).attr("cy"))); 
            that.board.selectAll(".visible").each( function(d,i) {
                var parent = d;
                if(parentNodes.indexOf(parent)>-1)
                {
                    var parentx = parseInt((d3.select(this).attr("cx")));
                    var parenty = parseInt((d3.select(this).attr("cy")));
                    var parentr = parseInt((d3.select(this).attr("cr")));                      
                    draw_arrow(that.board,parentx,parenty,childx,childy);
                }
             });
        });
    }

    // Resets Board to null state
    this.reset = function() {
        that.board.selectAll(".visible").style("fill",colors[0]);
        that.board.selectAll(".visible").style("stroke",that.strokecolor);
    }

    // Clones this board
    this.clone = function( callback ) {
        this.oldBoard = $("#canvas svg").attr("id","old");
        this.newBoard = that.oldBoard.clone().attr("id","new")
        callback();
    }
};


/**********************
* CODE FOR HYPOTHESES *
***********************/

var Hypotheses = function ( container, filename,condition, currenthypotheses, graph, nodeOrder,callback ) {
    // Initialize Variables
    var that = this;
    // Draw Divs
    $(container).append('<div id="cellcontainer"></div>');
    $('#cellcontainer').append('<div id="hypotheses"></div>');
    $("#hypotheses").hide();


    // Add each hypothesis
    for(h=0;h<currenthypotheses.length;h++) {
        // Get hypothesis
        var hypothesis = currenthypotheses[h];

        // Force hypothesis to stay at current value (i.e. current iteration of the loop) for the following
        (function(hypothesis) {
            // Get the name to be displayed
            var name = "Chip Type "+(h+1);
            // Add wraper for this hypothesis
            $('#hypotheses').append('<span id = '+hypothesis+'wrap '+'class="hypwrap"></span>');
            // And add header
            $('#'+hypothesis+'wrap').append('<div class = "hypheader"></div>');
            // And append hypothesis
            var thisHypothesis = new CircuitBoard( '#'+hypothesis+'wrap', filename,hypothesis);


            // When board has loaded , do the following
            thisHypothesis.onLoad(function () {
                thisHypothesis.board.attr("id",hypothesis);
                // Add name to header
                $('#'+hypothesis+'wrap'+' .hypheader').append(name);
                // Resize circuitboard (bigger for training)
                if (phase==='training'){
                    thisHypothesis.resize( "350px","250" );
                }
                else {
                    thisHypothesis.resize( "200px","160px" );
                }

                thisHypothesis.board.select("#Layer_2").style("opacity","0.5");
                // Draw circles
                thisHypothesis.drawCircles( nodeOrder ); 
                // Do not show statusbar, and grey out circles
                thisHypothesis.boardOnly();
                // Draw circuit diagram
                thisHypothesis.drawDiagram()
                // Call back 
                callback();
            })
        })(hypothesis);

        // Transition to smaller hypotheses
        this.shrink = function() {
            var allBoards = d3.select('#hypotheses').selectAll("svg")
            allBoards.transition()
                .duration(1000)
                // .attr("width", 100)
                .attr("height", "90px")
                .style("margin-left","0px")
                .style("margin-right","-50px")
                .style("margin-bottom","-20px")
                .select("#Layer_2").style("opacity","0");
    
            allBoards.selectAll(".visible").transition()
                .duration(1000)
                .style('stroke',"black")
                .style("fill","none");

        }

        // Transition back to new Hypotheses, adding on click
        this.grow = function() {
            var allBoards = d3.select('#hypotheses').selectAll("svg")
            allBoards.transition()
                .duration(500)
                .attr("width", "200px")
                .attr("height","160px")
                .style("margin-left","20")
                .style("margin-right","-30")
                .select("#Layer_2").style("opacity","0.5");
            allBoards.selectAll(".visible").transition()
                .duration(500)
                .style('stroke',"#7A7B7B"); 

        }
    }        
}



/*****************************
* CODE FOR INTERACTIVE BOARD *
******************************/

var MainBoard = function ( container, filename, condition, graph, currenthypotheses,nodeOrder,trials) {
    // Draw Divs
    $(container).append('<div id="canvas"></div>');

    if (phase =="training"){$("#canvas").css("margin-left","0px");};

    // Initialize Variables
    var that = this,
        currentBoard = new CircuitBoard( '#canvas', filename,graph ),
        timestamp = new Date().getTime(),
        timebeforeNew = ''; // For atempBetween and atempReset conditions: time after making a change and changing/resetting the board
    console.log(timestamp);


    // Animate Timer
    var timerStart = function(){

        var text = d3.select("#Layer_1").append('text')
                .attr('x',760)
                .attr('y',260)
                .attr("id","warntext")
                .style("font-size","35px");
        // $("#cellcontainer").after("<div class = 'warnbox' ></div>");
            d3.select("#canvas").select("#hourglass").select("#tophide")
               .transition().duration(maxDelay).ease('linear')
                 .attr("d", "M760.317,145.714c0,84.026,31.538,152.018,70.511,152.018c38.973,0,70.511-67.992,70.511-152.018L760.317,145.714L760.317,145.714z" );

            d3.select("#canvas").select("#hourglass").select("#botfill")
                .transition().duration(maxDelay).ease('linear')
                    .attr("d", "M760.317,449.75c0-84.026,31.538-152.018,70.511-152.018c38.973,0,70.511,67.992,70.511,152.018H760.317z");
            
            currentBoard.warn1 = setTimeout(function(){
                var timeRemain = maxDelay/2/1000;
                // $(".warnbox").append("<p class='warn'>"+timeRemain+" seconds remaining ($0.50 bonus)!</p>");
                // text.text(timeRemain + 's left!').style("stroke","red").style("fill","red");
                currentBoard.warn2 = setTimeout(function(){
                    // $(".warnbox").empty();
                    // $(".warnbox").append('<p class="warn">1 second remaining!</p>');
                    text.text('1s left!').style("stroke","red").style("fill","red");
                    currentBoard.warn3 = setTimeout(function(){
                        text.text('Time out!').attr('x',740).style("stroke","red").style("fill","red");
                        // $(".warnbox").empty();
                        // $(".warnbox").append("<p class='warn'>Time is up!</br></br>($0.00 bonus)</p>");
                        // Disable interventions (unbind click from board?)
                        // currentBoard.board.selectAll(".visible").on("click",function(){});

                        // Display "next trial" button that skips bonus screen

                            // $('.login-form .footer .button').show().unbind('click').click(function() {   
                            //     // that.recordBlock( selectedHyp, confidence );
                            //     currentblock++;
                            //     FullTask( container, condition );
                            // })

                    },1500)
                }, maxDelay/2 -1500)

            }, maxDelay/2);

            // STOP this function when an intervention is made!

            };

    // In atemporal between condition: replaces current board
    this.changeBoards = function( callback ) {
        console.log('changing boards')
        // Switch canvases
        $('.oldcanvas').remove();
        $("#canvas").attr("class","oldcanvas");
        // Clone current board, and when finished change selector variables to map to the new board
        currentBoard.clone(function() {
            $("<div id=\"canvas\" class = \"newcanvas\"></div>").insertAfter(".oldcanvas").hide();
            $(".newcanvas").append(currentBoard.newBoard);
            currentBoard.board = d3.select("#new");
            currentBoard.reset();
            currentBoard.hourglass = currentBoard.board.selectAll("#hourglass");
            currentBoard.drawCircles(nodeOrder);
        });

        // Slide out old and slide in new board (or new canvas rather)
        $(".oldcanvas").hide("slide", { direction: "left" },600);
        $(".oldcanvas").attr("id","oldcavas");// Change old canvas' id so not to interfere with #canvas selections
        setTimeout(function(){$(".newcanvas").show("slide", { direction: "right" }, 800);},610);
        setTimeout(function(){
        callback();},1400);// Call back after new board has arrived
    }


    this.recordTrial = function(){
        this.rt = (new Date().getTime()) - timestamp;
        if (nodeNames.length < 4) {
            newNodeState = currentBoard.newState
            newNodeState.push('none')
        }
        else {
            newNodeState = currentBoard.newState
        }

        var trialvals = [uniqueId,maxDelay,phase,currenthypotheses,graph,currentblock, currenttrial,newNodeState,currentBoard.intervention,currentBoard.changedNode,this.rt,timebeforeNew];

        psiTurk.recordTrialData(trialvals);
        psiTurk.saveData();

    }


    // When board has loaded , do the following --> This is where I want the timer to start
    currentBoard.onLoad(function(){
            // Resize circuitboard 
            currentBoard.resize( "440px","370px" );
            // Draw circles
            currentBoard.drawCircles( nodeOrder );

            if (phase == 'task'){
                    timerStart();
            }

            // Show maximum Payment on CircuitBoard --> FLAG: need to fix maxPayment to work with timer
            // $("#canvas #statusmax").text('$'+maxPayment);

            // Hide status bar during training
            if (phase == 'training')
            {
                currentBoard.board.selectAll("#hourglass").style("display","none"); // FLAG: need to display hourglass in training too
            }


            // Go through trials
            var runTrials = function( ) {
                currentBoard.enableClicking(function(){

                    currenttrial++;
                    // $('#secondbutton').remove();
                    if (currenttrial <= trials)
                    {
                       // currentBoard.setStatus(currenttrial); // FLAG: need to replace with new timer function
                    }
                    if ((currenttrial == 1 && phase == 'task') | (currenttrial == trials) )
                    {   
                        $('input[type="button"][name="continue"]').show()
                    }

                    
                    that.recordTrial();

                    if(phase == 'task'){
                        clearTimeout(currentBoard.warn1); 
                        clearTimeout(currentBoard.warn2);
                        clearTimeout(currentBoard.warn3); // Stop warnings
                        
            
                        if (that.rt<maxDelay){
                            var reward = Math.round( 100 * ((maxDelay-that.rt) / maxDelay ) * maxPayment ) / 100;
                            d3.select("#warntext").text('Bonus: $'+reward).style("stroke","green").style("fill","green").attr('x',690);
                        }
                                             
                        currentBoard.board.selectAll(".visible").on("click",function(){});
                        d3.select("#canvas").select("#hourglass").select("#tophide").transition().duration(0);
                        d3.select("#canvas").select("#hourglass").select("#botfill").transition().duration(0); // Stop sandclock


                    }


                    timestamp = new Date().getTime();
                    /* Starting timestamp for next trial (in temporal condition), 
                    and beginning of waiting time before changing/resetting board*/
   
                    
                    if (condition=='temporal')
                    {   
                        runTrials();
                    }
                    else if (condition == 'atempBetween')
                    {   
                        /*$('.login-form .footer').append('<input type="button" name="new" value="Next Chip" class="button" id="secondbutton" />').unbind();
                        $('#secondbutton').click(function() {
                            $('#secondbutton').remove();
                            
                            timebeforeNew = (new Date().getTime())-timestamp; // Get time after trial end and requesting new board

                            // Change Boards and start new timestamp after
                            that.changeBoards( function() {
                                timestamp = new Date().getTime();// Starting timestamp for next trial
                                $('#secondbutton').show();
                            } );

                            runTrials();
                        })*/
                        // runTrials();
                    }
                    else if (condition == 'atempReset' && phase == 'training')
                    {   

                        $('#secondbutton').show();
                        $('.login-form .footer').append('<input type="button" name="reset" value="Reset" class="button" id="secondbutton"/>').unbind().click(function() {
                            $('#secondbutton').remove();
                            // console.log('reset button clicked')
                            timebeforeNew = (new Date().getTime())-timestamp; // Get time after trial end and resetting
                            timestamp = new Date().getTime();// Starting timestamp for next trial                    
                            currentBoard.reset();
                            runTrials();
                        }) 
                        // runTrials();
                    }

                    console.log('intervention over, run this again!');
                    
                })
            } 

            // if (phase == 'task'){
            //     timerStart();
            // }
            
            // Start running trials
            runTrials();
  
        })
}


/********************
* CODE FOR TRAINING *
*********************/

var Training = function ( container, condition ) {
    // Initialize Variables//
    var that = this,
        nodeOrder =  [nodeNames[0],nodeNames[1]], // Nodes in normal order
        graph = 'Chain4',
        currenthypotheses = ['Chain4']; // Single hypothesis;// Simple chain
        
    // Global
    phase = 'training';
    currenttrial = 0;
    trials = noTrainingtrials;


    // Draw single hypothesis on screen 
    this.trainHypothesis = function( callback ) {
        this.trainHyp = new Hypotheses( container, 'static/images/training.svg',condition, currenthypotheses, graph, [nodeOrder[0],nodeOrder[1]], function() {
            $("#hypotheses").show();
            // Hide Header
            $(".hypheader").empty();
            // $('.login-form .footer .button').hide();
            if( callback ) callback();
        } );
    }

    // Load main training board
    this.trainBoard = function( callback ) {
        that.trainHyp.shrink();
        // ENABLE BEFORE RUNNING!!
        $('.login-form .footer .button').hide();
        setTimeout(function(){
            var interactiveBoard = new MainBoard(container, 'static/images/training.svg', condition, graph, currenthypotheses,nodeOrder, trials);
        },1000);
    }

    this.recordBlock = function(){
        var timestamp = new Date().getTime();
        var fromstart = timestamp - begintime;
        var blockvals = [uniqueId,"trainingend",currenthypotheses,graph,currentblock,data,confidence,selectedHyp,fromstart];
        psiTurk.recordTrialData(blockvals );
        psiTurk.saveData();
    }
}



/****************
* CODE FOR TASK *
*****************/

var FullTask = function ( container, condition ) {
    // Initialize Variables//
    var that = this,
        nodeOrder =  data1.sort( randOrd ), // Random order of nodes on screen
        taskpage = [],
        interactiveBoard;
        
    // global //
    phase = 'task';
    trials = paidTrials;
    currenttrial = 0;

    // Show task page //
    $.ajax({ 
        url: "task-1.html",
        success: function(page){ taskpage = page; },
        async: false
    });
    $('body').html( taskpage );



    //  Choose stimuli
    var currenthypotheses = allcomparisons[currentblock-1]
    // Randomize order of graphs (randomize which one is correct)
    currenthypotheses = _.shuffle(currenthypotheses);
    var graph = currenthypotheses[0]
    var alternative = currenthypotheses[1];

    // Randomize order of graphs for presentation
    currenthypotheses = _.shuffle(currenthypotheses)
    // console.log(currenthypotheses)

    
    // Slider function //
    this.drawSlider = function() {
        $("#canvas").append('<p id = "slidertext" class = "slider">How confident are you about your decision?<br><br></p>'); // Append slider text 
        $("#canvas").append('<div id = "slidercontainer" class = "slider" </div>'); // Append slider container
        $("#slidercontainer").append('<span id = "sliderlabelleft" class = "slider">Not at all confident</span>'); // Append slider label
        $("#slidercontainer").append('<span id = "sliderlabelright" class = "slider">Very confident</span>'); // Append slider label
        $("#canvas").append('<div id = "slider" class = "slider"></div>'); // Append slider div
        $("#slider" ).slider(); // Append slider
        $("#slider a").css("left","50%") // Adjust position
    }

    // Block recording function
    this.recordBlock = function(selectedHyp, confidence) {
        var timestamp = new Date().getTime();
        var fromstart = timestamp - begintime;
        var blockvals = [uniqueId,"blockend",currenthypotheses,graph,/*data,*/currentblock,nodeOrder,confidence,selectedHyp,fromstart];
        psiTurk.recordTrialData( blockvals );
        psiTurk.saveData();
    }

    // Instructions during the task
    this.taskInstruct = function() {
        if (condition == 'atempBetween') {
            this.text = 'chips';
        }
        else {
            this.text = 'chip';
        }

        $('.col1').html('<p><b>Find out which chip diagram is correct by changing the components of the '+that.text+'!</b></p>\
            <br><p>You have to set a component at least once, before proceeding.</p><br><p><i>Click \"Finished Testing\" once you think you have identified the '+that.text+'.</i></p>')
    }


    // Instructions for testing
    this.selectionInstruct = function() {
        $('.col1').html('<p><b>Which chip diagram is correct?</b></p>\
            <p>Click on the diagram that you think best describes the '+that.text+' that you tested.</p>')
    }

     // Task Order //

     $(".button").hide();

    // Draw Hypotheses on screen (only show once all have been drawn)

    if (graphs.indexOf(graph) > fournodeGraphs -1 ) {
        nodeNames = nodeNames2;
        states = states2
        nodeOrder = data2.sort(randOrd)
    }
    else {
        nodeNames = nodeNames1;
        states = states1
        nodeOrder = data1.sort(randOrd)
    }

    // Show and immediately shrink hypotheses
    var allHypotheses = new Hypotheses( container, 'static/images/mainboard.svg',condition, currenthypotheses, graph, nodeOrder, function() {
        $("#hypotheses").show();
        allHypotheses.shrink();
    } );  

    
    // Display interactive board (do this straight away, wihout waiting for click)
    setTimeout(function(){
            interactiveBoard = new MainBoard(container, 'static/images/mainboard.svg', condition, graph, currenthypotheses,nodeOrder,trials);
            // that.taskInstruct();
            $('.login-form .footer .button').hide().attr("value","Finished Testing").unbind('click').click(function() {
                $('#secondbutton').remove();
                that.blockEnd();
        })
    },1000);


    this.readyScreen = function(){ 
        $(".button").attr('value', 'Next');
        $(".header h1").html("Get Ready!");
        $(".task").html("<p id='readyprompt'><br/></br>Get ready for the next chip test!<br><br/></br>The timer will start shortly after you click \"Next\"</p>")
        $(".button").unbind( "click" );
        $(".button").click(function(){FullTask( container, condition );});
    }

    // End of Block function (brings back hypotheses, shows slider, etc) 
    this.blockEnd = function(){

        // Sliders and instructions
        that.drawSlider();
        that.selectionInstruct();
        d3.select("#canvas").selectAll("svg").remove() // remove main board
        allHypotheses.grow(); // bring back hypotheses
        $(".warnbox").remove();
        $('.login-form .footer .button').hide(); // Hide button
        $('.login-form .footer .button').attr("value","Next");

        // Enable clicking on hypotheses
        d3.selectAll("svg").on("click",function() {
            console.log("Hypothesis clicked")

            var selectedHyp =  d3.select(this).attr("id");

            // Red outline:
            d3.selectAll(".hypwrap")
                .style("border-width","0px");
            d3.select("#"+selectedHyp+"wrap")
                .style("border-width","5px")
                .style("border-color","red")
                .style("border-style","solid");
            
            
            // When hypothesis is selected, show slider and unbind any previous slidechange (when hypothesis is changed)
            $( "#slider" ).unbind("slidechange");
            $(".slider").show(); 

            $( "#slider" ).on( "slidechange", function( event, ui ) {
                // remove on click from hypotheses
                d3.select('#hypotheses').selectAll("svg").on("click",function(){});
                // remove slider event
                $( "#slider" ).unbind("slidechange");
                // Record confidencd
                var confidence = ui.value;

                // Calculate payment
                // console.log(interactiveBoard.rt)
                var possReward = ((maxDelay-interactiveBoard.rt) / maxDelay ) * maxPayment;
                possReward = Math.round( possReward * 100 ) / 100;
                if ( possReward >0 && selectedHyp==graph) { var reward = possReward; }
                else { var reward = 0; }

                // Only add payment after round 2
                
                payoffs.push(reward);
                

                // Feedback
                if ( selectedHyp==graph ) {
                    var feedback = '<p>Great job, you chose the correct diagram! ';
                }
                else {
                    var feedback = '<p><font color = "red">You chose the wrong chip diagram.</font> ';
                }

                // Payment info in training round
                if (currentblock<3) {
                    var payment = 'Outside of training, your potential bonus would be <b>$'+reward+'</b>.<br><br>';
                }
                // Payment info in real round
                else {
                    var payment = 'Your potential bonus from this section is <b>$'+reward+'</b>.<br><br>';
                }

                // Last training block test
                if ( currentblock == noNonPaidTrials) {
                    var trainingend = 'This was your <b>last training test</b>! All coming chip tests can be selected for your bonus.<br><br>';
                }
                else {
                    trainingend = '';
                }

                // End of experiment
                if ( currentblock == noBlocks ) {
                    $("<div>"+feedback+payment+'You finished the last chip test.<br><br>Click \"Next\" to find out how much you will be paid for participating in this study.</p>'+"</div>").insertAfter('#canvas')                  
                    $('.login-form .footer .button').show().unbind('click').click(function() { 
                        that.recordBlock( selectedHyp, confidence );
                        endTesting();
                    })
                }

                else if (currentblock == noNonPaidTrials) {
                    $(feedback+payment+trainingend+'Click \"Next\" to proceed to the next chip test.</p>').insertAfter('#canvas')                  
                    $('.login-form .footer .button').show().unbind('click').click(function() {   
                        that.recordBlock( selectedHyp, confidence );
                        currentblock++;
                        trainingOver( container );
                    })                    
                }

                // Move on to next block
                else {
                    $(feedback+payment+trainingend+'Click \"Next\" to proceed to the next chip test.</p>').insertAfter('#canvas')                  
                    $('.login-form .footer .button').show().unbind('click').click(function() {   
                        that.recordBlock( selectedHyp, confidence );
                        currentblock++;
                        that.readyScreen();
                        // FullTask( container, condition );
                    })
                }
                
            });
        })
    }
}




/*******************
* Getting Started *
********************/

// function start_experiment() {
//     console.log('starting everything');
//     begintime = new Date().getTime();
//     condition = 'atempReset';
//     setup();

//     comp4 = comparisons.slice(0,numFourNodes);
//     comp3 = comparisons.slice(numFourNodes,comparisons.length);

//     comp3 = _.shuffle(comp3);
//     comp4 = _.shuffle(comp4);

//     allcomparisons = comp4.concat( comp3 );


//     // Add training comparisons at the beginning (two training blocks)
//     allcomparisons.splice(0, 0, ['Diamond','DiamondReverse'],['DiamondReverse','Diamond']);

    
//     vals = [uniqueId,condition,'start',begintime];

//     // var task = FullTask('.col2',condition);
//     instructobject = new Instructions(['instruct-1','instruct-2', 'instruct-3', 'instruct-4','instruct-5','instruct-6','instruct-7','instruct-8','instruct-9','instruct-10','instruct-11','instruct-12','instruct-13','instructCheck','instruct-14','instruct-15']);
// }


// When content is loaded, start instructions
$(window).load( function(){
    console.log('starting everything');
    begintime = new Date().getTime();
    condition = 'atempReset';
    setup();

    // comp4 = comparisons.slice(0,20);
    comp3 = comparisons.slice(20,comparisons.length);

    comp3 = _.shuffle(comp3);
    // comp4 = _.shuffle(comp4);

    // allcomparisons = comp4.concat( comp3 );
    allcomparisons = comp3;

    // Add training comparisons at the beginning (two training blocks)
    allcomparisons.splice(0, 0, ['Diamond','DiamondReverse'],['DiamondReverse','Diamond']);

    noBlocks = allcomparisons.length;
    
    vals = [uniqueId,condition,'start',begintime];

    // var task = FullTask('.task',condition);
    var instructobject = new Instructions(['instruct-1','instruct-2', 'instruct-3', 'instruct-4','instruct-5','instruct-6','instruct-7','instruct-8','instruct-9','instruct-10','instruct-11','instruct-12','instruct-13','instructCheck','instruct-14','instruct-15']);
});



function setup() {
    //Provide opt-out 
    window.onbeforeunload = function() {
        console.log('quitting the experiment')
        psiTurk.saveData();
        $.ajax("quitter", {
            type: "POST",
            data: {uniqueId: uniqueId}
        });
        //  alert(msg)
        return "You will NOT be able to return to the experiment after leaving.";
    };

    // $(window).on("beforeunload", function(){
    //     // psiTurk.saveData();
        
    //     $.ajax("quitter", {
    //             type: "POST",
    //             data: {uniqueId: uniqueId}
    //     });
    //     alert(msg);
    //     return "Are you sure you want to leave the experiment?";
    // });
}



/***************************
* Finish up  & Data Saving *
****************************/

function trainingOver( container ) {
    $.ajax({ 
        url: "trainingEnd.html",
        success: function(page){ traininend = page; },
        async: false
    });
    // NOTE: I made these global, because I could not get them to work on the page with any sort of local variable
    randomSection = Math.ceil(Math.random()*payoffs.length);
    bonus = payoffs[randomSection-1];
    bonus = Math.round( bonus * 100 ) / 100;
    payment = bonus+fixedPayment;
    $('body').html( traininend );

    $('.login-form .footer .button').click(function () {
        payoffs = [];
        var task = FullTask('.task',condition);
    })
}


 function endTesting() {

    // NOTE: I made these global, because I could not get them to work on the page with any sort of local variable
    randomSection = Math.ceil(Math.random()*payoffs.length);
    bonus = payoffs[randomSection-1];
    payment = bonus+fixedPayment;
    psiTurk.recordUnstructuredData('bonus', bonus);
    psiTurk.saveData();

    // setTimeout(function(){
    //     psiTurk.computeBonus('compute_bonus', function() {}); 
    // },100);
    
    psiTurk.showPage( "paymentPage.html" )

    $('.login-form .footer .button').click(function () {
        Quest = new Questionnaire();
    });
}



var Questionnaire = function() {

    var error_message = "<h1>Oops!</h1><p>Something went wrong submitting your HIT. This might happen if you lose your internet connection. Press the button to resubmit.</p><button id='resubmit'>Resubmit</button>";

    record_responses = function() {

        psiTurk.recordTrialData(['postquestionnaire', 'submit']);

        // record questionnaire answers
        $('textarea').each( function(i, val) {
                psiTurk.recordUnstructuredData( this.id,  this.value);
                psiTurk.saveData();

        });
        $('select').each( function(i, val) {
                psiTurk.recordUnstructuredData( this.id,  this.value);
                psiTurk.saveData();
        });
        $('input').each( function(i, val) {
                psiTurk.recordUnstructuredData( this.id,  this.value);
                psiTurk.saveData();
        });

    };
    
    finish = function() {
        psiTurk.saveData({
            success: function(){
                psiTurk.computeBonus('compute_bonus', function() { 
                    psiTurk.completeHIT(); // when finished saving compute bonus, the quit
                }); 
            }, 
            error: prompt_resubmit});
    };
    
    prompt_resubmit = function() {
        replaceBody(error_message);
        $("#resubmit").click(resubmit);
    };

    resubmit = function() {
        replaceBody("<h1>Trying to resubmit...</h1>");
        reprompt = setTimeout(prompt_resubmit, 10000);
        
        psiTurk.saveData({
            success: function() {
                clearInterval(reprompt); 
                finish();
            }, 
            error: prompt_resubmit}
        );
    };

    // var completeHIT = function() {
    //     // save data one last time here?
    //     window.location= adServerLoc + "?uniqueId=" + psiTurk.taskdata.id;
    // }



    // Show Wason Selection task and save data on click 
    // var wason = function() {
    //     psiTurk.showPage("Wason.html");

    //     d3.xml("static/images/Wason.svg", "image/svg+xml", function( xml ) {
    //         var node = document.importNode(xml.documentElement, true);
    //         $(".login-form center").append(node); 
            
    //         // Record Clicking
    //         var selectedCards = [];

    //         d3.select("#cards")
    //             .selectAll("g")
    //             .on("click",function(d,i) {


    //                 var thiscard = d3.select(this);
    //                 var thisbox = thiscard.select("path");
    //                 var thisID = thiscard.attr("id");

    //                 console.log(thisbox)

    //                 if (thisbox.style("stroke-width") == "10px"){
    //                     thisbox.style("stroke-width","5px")
    //                     thisbox.style("stroke","black");

    //                     var index = selectedCards.indexOf( thisID );
    //                     if (index > -1) {
    //                     selectedCards.splice(index, 1);
    //                     }

    //                 }
    //                 else {
    //                     thisbox.style("stroke-width","10px"),
    //                     thisbox.style("stroke","red");;
    //                     selectedCards.push( thisID );
    //                 }
                    
    //                 console.log(selectedCards)
    //         });

    //     })

    //     $(".button").on("click").function() {
    //         psiTurk.recordUnstructuredData( "Wason",  selectedCards);
    //         psiTurk.saveData();
    //     }
    // }


    // Load the questionnaire snippet 
    psiTurk.showPage('postquestionnaire.html');
    psiTurk.recordTrialData(['postquestionnaire', 'begin']);
    
    $("#continue").click(function () {
        window.onbeforeunload = function(){};
        record_responses();
        psiTurk.teardownTask();
        psiTurk.saveData({success: finish, error: prompt_resubmit});
    });
    
};




       
       