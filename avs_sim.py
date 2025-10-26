import pygame
import math

class Envir:
    def __init__(self,dimensions):
        # colors
        self.white = (255, 255, 255)
        self.black = (0, 0, 0)
        self.red = (255, 0, 0)
        self.green = (0, 255, 0)
        self.blue = (0, 0, 255)
        self.yellow = (255, 255, 0)
        #map dims
        self.height = dimensions[0]
        self.width = dimensions[1]
        #window settings
        pygame.display.set_caption("Sonic AV")
        self.map = pygame.display.set_mode((self.width, self.height))
        #text variables
        self.font=pygame.font.SysFont('Arial',50)
        self.text=self.font.render('default',True,self.white,self.black)
        self.textRect=self.text.get_rect()
        self.textRect.center=(dimensions[1]-600, dimensions[0]-100)

        #trail
        self.trail_set=[]





    def write_info(self, Vl, Vr, theta):
        txt=f"Vl = {Vl} Vr = {Vr}   theta = {int(math.degrees(theta))} "
        self.text=self.font.render(txt,True,self.white, self.black)
        self.map.blit(self.text,self.textRect)

    def trail(self,pos):
        for i in range(0, len(self.trail_set)-1):
            pygame.draw.line(self.map,self.green,(self.trail_set[i][0],self.trail_set[i][1]),
                             (self.trail_set[i+1][0],self.trail_set[i+1][1]))
        if len(self.trail_set)>3000:
            self.trail_set.pop(0)
        self.trail_set.append(pos)

    def robot_frame(self,pos,rotation):
        n=80

        centerx, centery=pos
        x_axis=(centerx + n*math.cos(-rotation), centery + n*math.sin(-rotation))
        y_axis=(centerx + n*math.cos(-rotation+math.pi/2),
                centery + n*math.sin(-rotation+math.pi/2))
        pygame.draw.line(self.map,self.red,(centerx,centery),x_axis,3)
        pygame.draw.line(self.map,self.blue,(centerx,centery),y_axis,3)

    def draw_waypoint(self):
        if self.waypoint:
            pygame.draw.circle(self.map, self.yellow, self.waypoint, self.waypoint_radius, 3)
            pygame.draw.circle(self.map, self.yellow, self.waypoint, 2)


class Robot:
    def __init__(self,startpos,robotImg,width):
        self.m2p=3779.52 #meters to pixels
        #robot dimensions and position
        self.w=width
        self.x=startpos[0]
        self.y=startpos[1]
        self.theta=0
        self.vl=0.01*self.m2p
        self.vr=0.01*self.m2p
        self.maxspeed=0.02*self.m2p
        self.minspeed=-0.02*self.m2p
        # graphics
        self.img=pygame.image.load(robotImg)
        self.rotated=self.img
        self.rect=self.rotated.get_rect(center=(self.x,self.y))

        # autonomous navigation
        self.autonomous_mode = False
        self.target = None
        self.arrival_threshold = 5 # pixels

    def draw(self,map):
        map.blit(self.rotated,self.rect)

    def move(self,event=None):

        if event is not None:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_w:
                    self.vl+=0.001*self.m2p
                elif event.key == pygame.K_s:
                    self.vl-=0.001*self.m2p
                elif event.key == pygame.K_q:
                    self.vr+=0.001*self.m2p
                elif event.key == pygame.K_a:
                    self.vr-=0.001*self.m2p

        self.x+=((self.vl+self.vr)/2)*math.cos(self.theta)*dt
        self.y-=((self.vl+self.vr)/2)*math.sin(self.theta)*dt
        self.theta+=((self.vr-self.vl)/self.w)*dt
        #reset theta
        if self.theta>2*math.pi or self.theta<-2*math.pi:
            self.theta=0
        #set maximum speed
        self.vr=min(self.vr,self.maxspeed)
        self.vl=min(self.vl,self.maxspeed)
        #set minimum speed
        self.vr=max(self.vr,self.minspeed)
        self.vl=max(self.vl,self.minspeed)


        self.rotated=pygame.transform.rotozoom(self.img,math.degrees(self.theta),0.03)
        self.rect=self.rotated.get_rect(center=(self.x,self.y))

    def navigate_to(self, target):
        """Navigate autonomously to a target point"""
        if target is None:
            return

        # Calculate distance to target
        dx = target[0] - self.x
        dy = target[1] - self.y
        distance = math.sqrt(dx**2 + dy**2)

        # Check if we've arrived
        if distance < self.arrival_threshold:
            self.vl = 0
            self.vr = 0
            self.autonomous_mode = False
            self.target = None
            return

        # Calculate desired heading (angle to target)
        desired_theta = math.atan2(-dy, dx)  # negative dy because y-axis is inverted

        # Calculate heading error
        error = desired_theta - self.theta
        # Normalize error to [-pi, pi]
        while error > math.pi:
            error -= 2 * math.pi
        while error < -math.pi:
            error += 2 * math.pi

        # Proportional controller gains
        k_angular = 0.5  # Angular velocity gain
        k_linear = 0.3   # Linear velocity gain

        # Calculate base speed (slower when far, faster when close but not too fast)
        base_speed = min(distance * k_linear * 0.01, 0.015) * self.m2p

        # Calculate wheel velocities using differential drive
        angular_velocity = k_angular * error

        # Set wheel velocities
        self.vl = base_speed - angular_velocity * self.w / 2
        self.vr = base_speed + angular_velocity * self.w / 2

        # Clamp to max/min speeds
        self.vl = max(min(self.vl, self.maxspeed), self.minspeed)
        self.vr = max(min(self.vr, self.maxspeed), self.minspeed)





#initialization
pygame.init()

#start position
start=(500,100)

#dimensions
dims=(600,1200)


#Running or Not
running=True

#the environment
environment=Envir(dims)

#the robot
robot=Robot(start,"/Users/furthergalaxy/Desktop/AVS/robotImg.png",0.01*3779.52)

lasttime=pygame.time.get_ticks()
#dt
dt=0
#simulation loop
while running:
    #activate the quit button
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        # Handle mouse clicks for autonomous navigation
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                robot.target = event.pos
                robot.autonomous_mode = True
                environment.waypoint = event.pos

    dt=(pygame.time.get_ticks()-lasttime)/1000
    lasttime=pygame.time.get_ticks()

    # Update robot position
    if robot.autonomous_mode:
        robot.navigate_to(robot.target)
    robot.move()

    # Render everything
    environment.map.fill(environment.black)
    environment.draw_waypoint()
    environment.write_info(int(robot.vl),int(robot.vr),robot.theta)
    robot.draw(environment.map)
    environment.trail((robot.x,robot.y))
    environment.robot_frame((robot.x,robot.y),robot.theta)
    pygame.display.update()