; Hardware registers, cartridge memory and variables

VSYNC   = $00
VBLANK  = $01
WSYNC   = $02
NUSIZ0  = $04
NUSIZ1  = $05
COLUP0  = $06
COLUP1  = $07
COLUPF  = $08
COLUBK  = $09
CTRLPF  = $0A
REFP0   = $0B
REFP1   = $0C
PF0     = $0D
PF1     = $0E
PF2     = $0F
RESP0   = $10
RESP1   = $11
AUDC0   = $15
AUDF0   = $17
AUDV0   = $19
AUDV1   = $1A
GRP0    = $1B
GRP1    = $1C
HMP0    = $20
HMP1    = $21
VDELP0  = $25
VDELP1  = $26
HMOVE   = $2A
HMCLR   = $2B
SWCHA   = $0280
SWCHB   = $0282
INPT4   = $0C
INTIM   = $0284
TIM64T  = $0296
TIM1024T = $0297

; ---- E7 cartridge ---------------------------------------------------------
; $F000-F7FF: ROM bank 0-6, or the 1 KB RAM (write at $F000, read at $F400)
; $F800-F9FF: one of four 256-byte RAM pages (write at $F800, read at $F900)
; $FA00-FFFF: always the last 1.5 KB of ROM
BANK    = $1FE0                 ; read BANK+n to select ROM bank n
RAM1K   = $1FE7                 ; read to select the 1 KB RAM
PAGE    = $1FE8                 ; read PAGE+n to select 256-byte page n
W       = $400                  ; 1 KB RAM: write address = read address - W
WP      = $100                  ; 256-byte page: write address = read address - WP

; ---- Picture memory, 1 KB RAM. Scanline n of the map is stored at 167-n ----
SHAPE0  = $F400                 ; Jack's shape, one byte a scanline (+1 zero byte)
SHAPE1  = $F500                 ; guards' shapes
TINT0   = $F600                 ; Jack's colours
TINT1   = $F700                 ; guards' colours
LINES   = 168
; The last 84 bytes of each page hold six background tables of 14 bytes.
; Tables run in the order pattern*4+register, and map row r is stored at 13-r.
PFTAB   = $F400+172

MAXGUARDS = 4

; ---- Page 0 of the 256-byte RAM --------------------------------------------
PFTAB6  = $F900                 ; the last four background tables
NUDGE   = $F900+56              ; fine position of the guard sprite for each row
HUD     = $F900+70              ; status bar, 6 columns of 10 lines
ROWBUF  = $F900+130             ; one row of background bytes while a level loads
MAXHOLES = 12
HOLEC   = $F900+158             ; holes: column, row, time left
HOLER   = HOLEC+MAXHOLES
HOLET   = HOLER+MAXHOLES
MAXEDITS = 6
EDLO    = HOLET+MAXHOLES        ; waiting background edits: address, AND, OR
EDHI    = EDLO+MAXEDITS
EDAND   = EDHI+MAXEDITS
EDOR    = EDAND+MAXEDITS
PLANNED = EDOR+MAXEDITS         ; the row each guard's sprite move is planned on
; Page 3 holds the sprite shapes and their colours, copied from ROM at power-on
JackArt  = $F900
GuardArt = JackArt+66
JackCol  = GuardArt+44
GuardCol = JackCol+11
EmberCol = GuardCol+11          ; guards carrying an ember
ARTSIZE  = 143
OLDLOOK  = EmberCol+11           ; how each guard looked when last drawn (+1 for Jack, not used)
; The rest of page 3 belongs to front.asm and sound.asm. Write to NAME-WP.
TEXT     = OLDLOOK+5             ; the status bar's 12 characters, 0-9 and then L, X, space
DIRTY    = TEXT+12               ; how many of its six columns still have to be redrawn
LEVEL    = DIRTY+1               ; 0-23
LOOPS    = LEVEL+1               ; times all the levels have been finished
START    = LOOPS+1               ; the level a new game starts on
TITLE    = START+1               ; nonzero on the title screen
GRUN     = TITLE+1               ; how fast the guards run and climb
GCLIMB   = GRUN+1
SNDPOS   = GCLIMB+1              ; two voices: the note being played, 0 for none
SNDLEFT  = SNDPOS+2              ; and for how much longer
OLDSW    = SNDLEFT+2             ; Reset and Select when last looked at
PULSE    = OLDSW+1               ; until the next beat of the boiler
OLDSTATE = PULSE+1               ; what Events saw last time
OLDEMB   = OLDSTATE+MAXGUARDS
OLDDEAD  = OLDEMB+1
OLDDIG   = OLDDEAD+1
OLDSTEP  = OLDDIG+1
SOON     = OLDSTEP+1             ; quick beats left
FRONTSIZE = SOON+1-OLDLOOK
; Pages 1 and 2 hold the tile map, 7 rows of 28 each
TILEMAP = $F900

ROWS    = 14
COLS    = 28
MAPX    = 24                    ; first pixel of the map
SPRH    = 11                    ; sprite height

; Tiles
T_EMPTY = 0
T_STONE = 1
T_BED   = 2
T_LADDER = 3
T_ROPE  = 4
T_EMBER = 5
T_FALSE = 6
T_EXIT  = 7                     ; the exit ladder, hidden until every ember is collected
T_HOLE  = 8
T_PLUG  = 9                     ; a hole with a guard in it: Jack can walk over him

TILE    = $0F                   ; which bits of a map byte are the tile
STEPOFF = $10                   ; set on ladders where a guard can step off to one side

CREAM   = $2E
CLAY1   = $36
CLAY2   = $34
CLAY3   = $32
CLAY4   = $30
HUDCOL  = $0C

        seg.u vars
        org $80
frame   ds 1
tmp     ds 8
ptr     ds 2
ptr2    ds 2
saveS   ds 1
hudRow  ds 1
hudTmp  ds 1
jackX   ds 1                    ; 0-108, pixels from the left of the map
jackY   ds 1                    ; 0-156, scanline of the top of the sprite
jackArt ds 1                    ; offset into JackArt
jackFlip ds 1                   ; 8 to draw him mirrored
jackDir ds 1                    ; 0 facing right, 8 left
jackCol ds 1
jackRow ds 1
jackDead ds 1                   ; counts down after he is caught; bit 7 = leave the level
runAcc  ds 1
climbAcc ds 1
fireOld ds 1
digTime ds 1                    ; counts down while he digs
digSide ds 1
digCol  ds 1
digRow  ds 1
edits   ds 1                    ; background edits waiting
holeNow ds 1
hold    ds 1                    ; nonzero stops all movement: WAITMOVE, PAUSED, or 1 in tests
guards  ds 1                    ; how many guards this level has
guardX  ds MAXGUARDS
guardY  ds MAXGUARDS
guardArt ds MAXGUARDS           ; offset into GuardArt
oldGuard ds MAXGUARDS           ; where each sprite was last drawn
oldJack ds 1                    ; (must follow oldGuard)
guardLo ds MAXGUARDS            ; the rows he owns, first and last
guardHi ds MAXGUARDS
guardState ds MAXGUARDS
guardPlan ds MAXGUARDS          ; where he is heading (see guards.asm)
guardTime = guardPlan           ; or, stuck in a hole or destroyed, how much longer
guardHas ds MAXGUARDS
gRunAcc ds 1
gClimbAcc ds 1
embers  ds 1                    ; how many Jack still needs
exitCol ds 1                    ; $FF if the level has none
exitRow ds 1                    ; next exit ladder tile to appear, $FF when it is all there
tWho    ds 1                    ; the guard being thought about
tRow    ds 1                    ; $FF = nobody
tStart  ds 1                    ; where the look along the row began
tCol    ds 1                    ; where it has got to
tEnd    ds 1                    ; leftmost column he can reach, $FF until known
tBest   ds 1                    ; cheapest way towards Jack, and the plan for it
tBestPlan ds 1
tAlt    ds 1                    ; cheapest detour
tAltPlan ds 1
spare   ds 1                    ; timer steps that guard decisions must leave unused
stackGuard ds 1                 ; tests check that the stack never gets down to here
varsEnd
closedHole = saveS              ; which hole closed this frame, $FF for none
DEADFRAMES = 60
LEVELOVER = $80                 ; from here on: leave the level. He has lost a life
FINISHED = $81                  ; climbed out
RESTART = $82                   ; Reset was pressed
QUIT    = $83                   ; Select was pressed
WAITMOVE = 2                    ; in hold: the level starts with the first move
PAUSED  = 8                     ; in hold: the colour switch
; Where the screen code goes at the end of each tile row: 15 return addresses.
; It pulls them off the stack with RTS, so this must end at $FF.
        org $E2
rowJump ds 30
STACK   = rowJump-1
        seg code

; Wait exactly {1} cycles (2 or more)
        mac sleep
.n      set {1}
        if .n & 1
        bit $80
.n      set .n-3
        endif
        repeat .n/2
        nop
        repend
        endm

; The same in fewer bytes, for the drawing code: DEC takes 5 cycles. Changes `tmp`.
        mac doze
left    set {1}
        if left > 4 && left != 6 && left != 8
        dec tmp
left    set left-5
        endif
        if left > 4 && left != 6 && left != 8
        dec tmp
left    set left-5
        endif
        if left
        sleep left
        endif
        endm

; Address of background table for pattern {1}, register {2} -> pfAddr
        mac pfaddr
.t      set {1}*4+{2}
        if .t < 24
pfAddr  set PFTAB+(.t/6)*256+(.t-(.t/6)*6)*14
        else
pfAddr  set PFTAB6+(.t-24)*14
        endif
        endm

; Stop the build if a timed loop crosses a page, which would add a cycle
        mac samepage
        if >{1} != >*
        echo "timed loop crosses a page:", {1}, *
        err
        endif
        endm
