# Flappy Dino — Development and AI Log

Taylor Jones  
 CMSI 1010  
Homework #5  





I created a separate GitHub repository and set up my project in VS Code. I established the necessary Python and Markdown files, along with a virtual environment for the project's dependencies. I established the basic mechanics of the game based on the assignment requirements and concepts covered in previous labs. The player would use the up and down arrows to navigate through obstacles, earning a point for each set of obstacles successfully passed. I also planned to incorporate a prehistoric background, a flying dinosaur, and volcanic rock formations. While setting up the project, I encountered issues installing Pygame because of my Python version. With troubleshooting assistance from AI, I switched to pygame-ce and worked through the Python interpreter issues in VS Code.

## Developing the Basic Game Mechanics

**Model:** ChatGPT (GPT-6.2)  
**Timestamp:** December 9, 2026, [Time]  
**Effort:** [Setting]

I began working through the basic game mechanics using concepts from previous labs and Homework #4. I focused on the player's movement, the positioning of obstacles, keyboard inputs, and how the scoring system would work. Since I had already worked with Pygame in previous assignments, I was familiar with the general structure of an interactive program.

I used AI to assist with implementing and reviewing the game mechanics, identifying potential issues, and organizing the code. I wanted to make sure I understood how the different functions interacted before moving on to the more creative aspects of the game.

## Character and Environment Design

**Model:** ChatGPT (GPT-6.2)  
**Timestamp:** December 9, 2026, [Time]  
**Effort:** [Setting]

I decided to make the main character a pterodactyl and change the traditional pipes into volcanic rock formations. I also wanted a small volcano in the background.

I requested assistance translating these designs into Pygame shapes. The character uses polygons, circles, and ellipses, while a sine function creates the wing animation.

## Storyline and Additional Mechanics

**Model:** ChatGPT (GPT-6.2)  
**Timestamp:** December 9, 2026, [Time]  
**Effort:** [Setting]

I developed the idea of the dinosaur racing against an asteroid before it hits Earth. I decided that the player would need to travel 1,000 units to escape extinction.

I requested assistance incorporating moving asteroids, a countdown, a distance counter, and a winning condition. The distance and score are tracked separately to maintain the original assignment requirements.

## File Writing and API Integration

**Model:** ChatGPT (GPT-6.2)  
**Timestamp:** December 9, 2026, [Time]  
**Effort:** [Setting]

I used AI to assist with the implementation of the file-writing and API requirements. The program uses append mode to preserve previous scores while recording the current datetime and score after each round.

The program also sends a request to the Quotes API and converts the JSON response into Python data to display a quote and its author.

## Final Organization

**Model:** ChatGPT (GPT-6.2)  
**Timestamp:** December 9, 2026, [Time]  
**Effort:** [Setting]

I requested assistance combining the updated features into a single organized program. The final structure includes separate functions, dataclasses, multiple game states, and comments explaining the main programming concepts.

## Reflection

My goal throughout this project was to create a version of flappy bird that I thought was cool. I developed the creative direction, prehistoric theme, character concept, volcanic environment, extinction storyline, and winning objective. Generative AI assisted with implementing these ideas, troubleshooting technical issues, and organizing the program. Through this project, I was able to explore how all the things that we learned in class can be used to create something like this/ 