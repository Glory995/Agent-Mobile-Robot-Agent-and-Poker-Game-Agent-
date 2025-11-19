# Make sure to have the server side running in V-REP:
# in a child script of a V-REP scene, add following command
# to be executed just once, at simulation start:
#
# simExtRemoteApiStart(19999)
# then start simulation, and run this program.
#
# IMPORTANT: for each successful call to simxStart, there
# should be a corresponding call to simxFinish at the end!
import Lab1_Agents_Task1_World as World
import random

# connect to the server
robot = World.init()
# print important parts of the robot
print(sorted(robot.keys()))


AGENT_TYPE = "reflex"  #"random", "fixed", "reflex", or "memory"


stuck_counter = 0
last_distance_to_block = float('inf')
strategy = "goto_block"  # "goto_block" or "random_walk"
strategy_timer = 0
collected_blocks = 0


print(f"RUNNING {AGENT_TYPE.upper()} AGENT")


while robot: # main Control loop
    
    simulationTime = World.getSimulationTime()
    if simulationTime%1000==0:
        # print some useful info, but not too often
        print ('Time:',simulationTime,\
               'ultraSonicSensorLeft:',World.getSensorReading("ultraSonicSensorLeft"),\
               "ultraSonicSensorRight:", World.getSensorReading("ultraSonicSensorRight"))
        energyInfo = World.getSensorReading("energySensor")
        print(f'  → Nearest block - Distance: {energyInfo.distance:.2f}, Direction: {energyInfo.direction:.2f}')
        if AGENT_TYPE == "memory":
            print(f'  → Strategy: {strategy}, Stuck counter: {stuck_counter}, Blocks collected: {collected_blocks}')

  
    
    # Task 1 Random
    if AGENT_TYPE == "random":
        
        speedLeft = random.uniform(-2, 2)
        speedRight = random.uniform(-2, 2)
        motorSpeed = dict(speedLeft=speedLeft, speedRight=speedRight)
    
    # Task 2 for Fixed 
    elif AGENT_TYPE == "fixed":
        cycle_time = simulationTime % 20000  # 20 second cycle
        
        if cycle_time < 5000:
            
            motorSpeed = dict(speedLeft=2, speedRight=2)# Move forward
        elif cycle_time < 7000:
            
            motorSpeed = dict(speedLeft=2, speedRight=-2) # Turn right
        elif cycle_time < 12000:
            
            motorSpeed = dict(speedLeft=2, speedRight=2) # Move forward
        elif cycle_time < 14000:
            
            motorSpeed = dict(speedLeft=-2, speedRight=2) # Turn left
        elif cycle_time < 19000:
            
            motorSpeed = dict(speedLeft=2, speedRight=2) # Move forward
        else:
           
            motorSpeed = dict(speedLeft=0, speedRight=0)  # Brief pause
    
    
   
    elif AGENT_TYPE == "reflex":
        
        
        
        leftDist = World.getSensorReading("ultraSonicSensorLeft")
        rightDist = World.getSensorReading("ultraSonicSensorRight")
        energySensor = World.getSensorReading("energySensor")
        
        
        OBSTACLE_THRESHOLD = 0.5
        
      
        block_direction = energySensor.direction
        block_distance = energySensor.distance
        
        #check threshold 
        if leftDist < OBSTACLE_THRESHOLD and rightDist < OBSTACLE_THRESHOLD:
            
            motorSpeed = dict(speedLeft=-1.5, speedRight=-1.5)
        elif leftDist < OBSTACLE_THRESHOLD:
            
            motorSpeed = dict(speedLeft=2, speedRight=-1)
        elif rightDist < OBSTACLE_THRESHOLD:
            
            motorSpeed = dict(speedLeft=-1, speedRight=2)
        
        # move twards  energy block
        elif abs(block_direction) < 0.2:
            
            motorSpeed = dict(speedLeft=2, speedRight=2)
        elif block_direction > 0:
            
            turn_speed = min(2, block_direction * 3)
            motorSpeed = dict(speedLeft=-turn_speed, speedRight=turn_speed)
        else:
            
            turn_speed = min(2, abs(block_direction) * 3)
            motorSpeed = dict(speedLeft=turn_speed, speedRight=-turn_speed)
    
    #Memory Agent
    elif AGENT_TYPE == "memory":
        
        leftDist = World.getSensorReading("ultraSonicSensorLeft")
        rightDist = World.getSensorReading("ultraSonicSensorRight")
        energySensor = World.getSensorReading("energySensor")
        
        block_direction = energySensor.direction
        block_distance = energySensor.distance
        
        OBSTACLE_THRESHOLD = 0.5
        STUCK_THRESHOLD = 300  
        STRATEGY_TIMEOUT = 500  
        
        
        if strategy == "goto_block":
            if abs(block_distance - last_distance_to_block) < 0.01:
                stuck_counter += 1
            else:
                stuck_counter = 0
            last_distance_to_block = block_distance
            
            
            if stuck_counter > STUCK_THRESHOLD:
                print(f"Stuck detected! Switching to random walk strategy.")
                strategy = "random_walk"
                strategy_timer = 0
                stuck_counter = 0
        
        if strategy == "random_walk":
            strategy_timer += 1
           
            if strategy_timer > STRATEGY_TIMEOUT:
                print(f"Timeout on random walk. Switching back to goto_block.")
                strategy = "goto_block"
                strategy_timer = 0
                last_distance_to_block = float('inf')
            
            d
            if random.random() < 0.7:
                motorSpeed = dict(speedLeft=1.5, speedRight=1.5)
            else:
                motorSpeed = dict(speedLeft=random.uniform(-2, 2), 
                               speedRight=random.uniform(-2, 2))
        
        else:  # strategy == "goto_block"
            
            if leftDist < OBSTACLE_THRESHOLD and rightDist < OBSTACLE_THRESHOLD:
                motorSpeed = dict(speedLeft=-1.5, speedRight=-1.5)
            elif leftDist < OBSTACLE_THRESHOLD:
                motorSpeed = dict(speedLeft=2, speedRight=-0.5)
            elif rightDist < OBSTACLE_THRESHOLD:
                motorSpeed = dict(speedLeft=-0.5, speedRight=2)
            
            
            elif abs(block_direction) < 0.15:
                
                motorSpeed = dict(speedLeft=2.5, speedRight=2.5)
            elif block_direction > 0:
                
                turn_intensity = min(2, block_direction * 4)
                motorSpeed = dict(speedLeft=-turn_intensity, speedRight=turn_intensity)
            else:
                
                turn_intensity = min(2, abs(block_direction) * 4)
                motorSpeed = dict(speedLeft=turn_intensity, speedRight=-turn_intensity)
    
    else:
       
        print("ERROR: Unknown AGENT_TYPE! Set to 'random', 'fixed', 'reflex', or 'memory'")
        motorSpeed = dict(speedLeft=0, speedRight=0)
        
   
    World.setMotorSpeeds(motorSpeed)
    
    
    if simulationTime%500==0:
        result = World.collectNearestBlock()
        if "collected" in result.lower():
            collected_blocks += 1
            print(f"★★★ ENERGY COLLECTED! Total blocks: {collected_blocks} ★★★")
            # Reset memory variables after collection
            if AGENT_TYPE == "memory":
                stuck_counter = 0
                last_distance_to_block = float('inf')