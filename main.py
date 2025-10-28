import ctypes
import math
import os

import glm
import numpy as np
from OpenGL.GL import *
from OpenGL.GL.shaders import *

os.environ["SDL_MAIN_USE_CALLBACKS"] = "1"
os.environ["SDL_RENDER_DRIVER"] = "opengl"

import sdl3

glContext = None
window = None

aPositionLocation = None
uColorLocation = None
uMvpMatrixLocation = None
projViewMatrix = None

vertexShaderSource = """
    attribute vec2 aPosition;
    uniform mat4 uMvpMatrix;

    void main()
    {
        gl_Position = uMvpMatrix * vec4(aPosition, 0.0, 1.0);
    }
"""
 
fragmentShaderSource = """
    uniform vec3 uColor;

    void main()
    {
        gl_FragColor = vec4(uColor, 1.0);
    }
"""

rhombuseVBO = None
rhombuseNum = 4

pentagonVBO = None
pentagonNum = 5

hexagonVBO = None
hexagonNum = 6

diskVBO = None
diskNum = 50

def createVBO(numberOfVertices):
    vertPositions = []
    radius = 1
    angle = 0
    angleStep = 360 / numberOfVertices
    vertPositions.extend([0, 0]) # Center
    for i in range(numberOfVertices + 1):
        x = radius * math.cos(math.radians(angle))
        y = radius * math.sin(math.radians(angle))
        vertPositions.extend([x, y])
        angle += angleStep
    vertPositions = np.array(vertPositions, dtype=np.float32)
    vertPosBuffer = glGenBuffers(1)
    glBindBuffer(GL_ARRAY_BUFFER, vertPosBuffer)
    glBufferData(GL_ARRAY_BUFFER, len(vertPositions) * 4,
        vertPositions, GL_STATIC_DRAW)
    return vertPosBuffer

@sdl3.SDL_AppInit_func
def SDL_AppInit(appstate, argc, argv):
    global glContext
    global window
    global projViewMatrix
    global aPositionLocation
    global uColorLocation
    global uMvpMatrixLocation
    global rhombuseVBO
    global pentagonVBO
    global hexagonVBO
    global diskVBO

    if not sdl3.SDL_Init(sdl3.SDL_INIT_VIDEO):
        sdl3.SDL_Log("Couldn't initialize SDL: %s".encode() % sdl3.SDL_GetError())
        return sdl3.SDL_APP_FAILURE

    sdl3.SDL_GL_SetAttribute(sdl3.SDL_GL_MULTISAMPLEBUFFERS, 1) # Enable MULTISAMPLE
    sdl3.SDL_GL_SetAttribute(sdl3.SDL_GL_MULTISAMPLESAMPLES, 2) # Can be 2, 4, 8 or 16

    windowTitle = "PySDL3, PyGLM, PyOpenGL".encode()
    window = sdl3.SDL_CreateWindow(windowTitle, 350, 350, sdl3.SDL_WINDOW_OPENGL)
    if not window:
        sdl3.SDL_Log("Couldn't create a window: %s".encode() % sdl3.SDL_GetError())
        return sdl3.SDL_APP_FAILURE

    # Create an OpenGL context
    glContext = sdl3.SDL_GL_CreateContext(window)
    if not glContext:
        sdl3.SDL_Log("Couldn't create a glContext: %s".encode() % sdl3.SDL_GetError())
        return sdl3.SDL_APP_FAILURE

    sdl3.SDL_GL_SetSwapInterval(1) # Turn on vertical sync

    glClearColor(0.2, 0.2, 0.2, 1)

    rhombuseVBO = createVBO(rhombuseNum)
    pentagonVBO = createVBO(pentagonNum)
    hexagonVBO = createVBO(hexagonNum)
    diskVBO = createVBO(diskNum)

    program = compileProgram(
        compileShader(vertexShaderSource, GL_VERTEX_SHADER),
        compileShader(fragmentShaderSource, GL_FRAGMENT_SHADER))
    glUseProgram(program)

    aPositionLocation = glGetAttribLocation(program, "aPosition")

    # Access the uniform variables in the shaders
    uColorLocation = glGetUniformLocation(program, "uColor")
    uMvpMatrixLocation = glGetUniformLocation(program, "uMvpMatrix")

    # Create an orthographic projection matrix and a view matrix
    projMatrix = glm.ortho(0, 300, 300, 0, 1, -1)
    viewMatrix = glm.lookAt(
        glm.vec3(0, 0, 1), # Position
        glm.vec3(0, 0, 0), # Target
        glm.vec3(0, 1, 0)) # Up vector
    # Combine them to one projView matrix
    projViewMatrix = projMatrix * viewMatrix

    return sdl3.SDL_APP_CONTINUE

@sdl3.SDL_AppEvent_func
def SDL_AppEvent(appstate, event):
    if sdl3.SDL_DEREFERENCE(event).type == sdl3.SDL_EVENT_QUIT:
        return sdl3.SDL_APP_SUCCESS

    return sdl3.SDL_APP_CONTINUE

def drawShape(pos, size, angle, color, vertPosBuffer, numberOfVertices):
    # Create a model matrix, that is, a matrix combining the
    # translation matrix, rotation matrix, and the scale matrix
    modelMatrix = glm.translate(glm.mat4(1), glm.vec3(pos.x, pos.y, 0))
    modelMatrix = glm.rotate(modelMatrix, math.radians(angle), glm.vec3(0, 0, 1))
    modelMatrix = glm.scale(modelMatrix, glm.vec3(size.x, size.y, 1))

    # Combine projView matrix and model matrix into one MVP matrix
    mvpMatrix = projViewMatrix * modelMatrix

    # Send MVP matrix to the vertex shader
    glUniformMatrix4fv(uMvpMatrixLocation, 1, GL_FALSE, glm.value_ptr(mvpMatrix))

    # Send a color to the fragment shader
    glUniform3fv(uColorLocation, 1, glm.value_ptr(color))

    glBindBuffer(GL_ARRAY_BUFFER, vertPosBuffer)
    glVertexAttribPointer(aPositionLocation, 2, GL_FLOAT, GL_FALSE, 0, ctypes.c_void_p(0))
    glEnableVertexAttribArray(aPositionLocation)

    # Draw
    glDrawArrays(GL_TRIANGLE_FAN, 0, numberOfVertices + 2)

@sdl3.SDL_AppIterate_func
def SDL_AppIterate(appstate):

    glClear(GL_COLOR_BUFFER_BIT)

    # First shape
    position = glm.vec2(200, 70)
    size = glm.vec2(50, 50)
    angle = 0
    color = glm.vec3(1, 0, 0)
    drawShape(position, size, angle, color, rhombuseVBO, rhombuseNum)

    # Second shape
    position = glm.vec2(80, 150)
    size = glm.vec2(30, 30)
    angle = 0
    color = glm.vec3(0, 1, 0)
    drawShape(position, size, angle, color, pentagonVBO, pentagonNum)

    # Third shape
    position = glm.vec2(150, 150)
    size = glm.vec2(30, 30)
    angle = 0
    color = glm.vec3(0, 1, 0)
    drawShape(position, size, angle, color, hexagonVBO, hexagonNum)

    # Fourth shape
    position = glm.vec2(150, 230)
    size = glm.vec2(50, 50)
    angle = 0
    color = glm.vec3(0.8, 0.8, 1)
    drawShape(position, size, angle, color, diskVBO, diskNum)

    sdl3.SDL_GL_SwapWindow(window)
    return sdl3.SDL_APP_CONTINUE

@sdl3.SDL_AppQuit_func
def SDL_AppQuit(appstate, result):
    global glContext
    sdl3.SDL_GL_DestroyContext(glContext)
    # SDL will clean up the window/renderer for us
