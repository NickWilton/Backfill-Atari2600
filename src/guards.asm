; The guards, and what Jack touches: guards, embers and the exit.
;
; Guards move from tile centre to tile centre. Each one owns a span of map rows, guardLo to
; guardHi, and spans never overlap: that is what lets all guards share one sprite without
; flicker. A guard takes every row he will need, down to where he will land, before he moves.

GUARDRUN  = 77                  ; pixels a frame, in 256ths: 13 frames a tile (Jack takes 10)
GUARDCLIMB = 230                ; scanlines a frame, in 256ths: 13 frames a tile
TRAPTIME  = 180                 ; frames stuck in a hole
GONETIME  = 60                  ; frames before a destroyed guard may return
DECIDETIME = 11                 ; the longest decision, in 64-cycle timer steps (long drops check for themselves)
PLANTIME  = 10                  ; PlanRows and what follows it

; Guard states. Those below G_UP stand still and need a decision.
G_ARRIVED = 0                   ; just reached the middle of a tile
G_READY   = 1                   ; following his plan
G_WANTOUT = 2                   ; in a hole, waiting for the row above to be free
G_ATTOP   = 3                   ; out of the hole, about to step to one side
G_GONE    = 4                   ; destroyed, waiting to return
G_UP      = 5
G_DOWN    = 6
G_LEFT    = 7
G_RIGHT   = 8
G_FALL    = 9
G_TRAPPED = 10
G_CLIMBOUT = 11

; guardPlan: bits 0-4 column to go to, then bit 7 down, bit 6 up or neither (just stand there).
; Bit 5 marks a detour, away from Jack. NOPLAN = still thinking.
NOPLAN  = $FF
P_DOWN  = $80
P_UP    = $40
P_DETOUR = $20
; guardHas: bit 7 carrying an ember. The rest records his last climb or drop, so that he doesn't
; undo a detour straight away: column, bit 6 it was down, bit 5 it was a detour.

who     = tmp
gCol    = tmp+1
gRow    = tmp+2
gHere   = tmp+3
gBelow  = tmp+4
rCol    = tmp+5
rRow    = tmp+6
rMax    = tmp+7
gRun    = hudRow                ; steps this frame
gClimb  = hudTmp
gFall   = rMax
rOff    = hudTmp
gNew    = hudRow
turn    = saveS
pgHere  = rCol
pgBelow = gRow
gCost   = hudTmp
gDir    = hudRow

        subroutine
GuardTick
        lda hold
        bne .rts0
        ldx closedHole
        bmi .noHole
        jsr HoleClosed
.noHole lda jackDead
        beq .play
.rts0   rts
.play   lda gRunAcc
        clc
        adc #GUARDRUN
        sta gRunAcc
        lda #0
        rol
        sta gRun
        lda gClimbAcc
        clc
        adc #GUARDCLIMB
        sta gClimbAcc
        lda #0
        rol
        sta gClimb
        lda frame
        and #1
        clc
        adc #1
        sta gFall
        ldx guards
        beq .noGuards
        dex
.step   ldy guardState,x
        cpy #G_UP
        bcc .gone
        lda StepHi-G_UP,y
        pha
        lda StepLo-G_UP,y
        pha
        rts
.gone   cpy #G_GONE
        bne StepNext
        lda guardTime,x
        beq StepNext
        dec guardTime,x
StepNext
        dex
        bpl .step
.noGuards
        jsr JackChecks
        lda #PLANTIME
        bne GuardDecide

; Decisions for guards that need one, for as long as there is time. Runs twice a frame: below the
; picture, leaving A timer steps for the rest, and again above it.
GuardDecideTop
        lda hold
        ora jackDead
        bne .rts
        lda frame               ; every other frame, so guards who can't move don't use up
        lsr                     ; the time others need for thinking
        bcs .rts
        lda #1
GuardDecide
        sta spare
        lda #MAXGUARDS
        sta turn
.decide lda INTIM
        bmi .rts                ; the timer has run out and wrapped round
        sbc spare               ; (carry doesn't matter: one step either way)
        bcc .rts
        cmp #DECIDETIME+1
        bcc .rts
        lda turn
        clc
        adc frame
        and #MAXGUARDS-1
        tax
        cpx guards
        bcs .skip
        lda guardState,x
        cmp #G_UP
        bcs .skip
        jsr Decide
.skip   dec turn
        bne .decide
.rts    rts

StepLo  .byte <(StUp-1),<(StDown-1),<(StLeft-1),<(StRight-1),<(StFall-1),<(StTrap-1),<(StOut-1)
StepHi  .byte >(StUp-1),>(StDown-1),>(StLeft-1),>(StRight-1),>(StFall-1),>(StTrap-1),>(StOut-1)

StLeft  lda gRun
        beq StepNext
        dec guardX,x
        ldy #22
        bne SideArt
StRight lda gRun
        beq StepNext
        inc guardX,x
        ldy #0
SideArt lda guardX,x
        and #3
        bne .moving
        sta guardState,x        ; G_ARRIVED
.moving and #2
        beq .even
        tya
        clc
        adc #11
        tay
.even   sty guardArt,x
        jmp StepNext

StUp    lda gClimb
        beq StepNext
        dec guardY,x
        ldy guardLo,x
        lda guardY,x
        cmp GRowTop,y
        bne ClimbArt
        sty guardHi,x
ArriveV lda #G_ARRIVED
        sta guardState,x
        lda guardY,x
ClimbArt
        and #4
        beq .a
        lda #11
.a      sta guardArt,x
StepOn  jmp StepNext

StDown  lda gClimb
        beq StepOn
        inc guardY,x
        ldy guardHi,x
        lda guardY,x
        cmp GRowTop,y
        bne ClimbArt
        sty guardLo,x
        beq ArriveV

StOut   lda gClimb
        beq StepOn
        dec guardY,x
        ldy guardLo,x
        lda guardY,x
        cmp GRowTop,y
        bne ClimbArt
        lda #G_ATTOP
        sta guardState,x
        jmp StepNext

StFall  lda guardY,x
        clc
        adc gFall
        ldy guardHi,x
        cmp GRowTop,y
        bcs .land
        sta guardY,x
        ldy guardLo,x
        cmp GRowTop+1,y
        bcc .on
        inc guardLo,x           ; out of the top row: someone else may have it
.on     jmp StepNext
.land   lda GRowTop,y
        sta guardY,x
        sty guardLo,x
        lda #G_ARRIVED
        sta guardState,x
        jmp StepNext

StTrap  dec guardTime,x
        beq .out
        lda guardTime,x
        cmp #40                 ; struggles before climbing out
        bcc ClimbArt
        jmp StepNext
.out    lda #G_WANTOUT
        sta guardState,x
        jmp StepNext

; ---- a hole has just closed: X = which one ------------------------------------
        subroutine
HoleClosed
        lda PAGE+0
        lda HOLEC,x
        asl
        asl
        sta gCol
        lda HOLER,x
        sta gRow
        tay
        ldx guards
        beq .rts
        dex
.guard  lda guardX,x
        cmp gCol
        bne .next
        lda guardY,x
        cmp GRowTop+1,y
        bcs .next               ; below it
        cmp GRowTop-1,y
        beq .above
        bcs .inside
.above  tya
        cmp guardHi,x           ; on his way into it: he now lands on top
        bne .next
        dec guardHi,x
        bpl .next
.inside lda #G_GONE
        sta guardState,x
        lda #GONETIME
        sta guardTime,x
        lda #$F0                ; off the map
        sta guardX,x
        sta guardY,x
        lda #15
        sta guardLo,x
        sta guardHi,x
.next   dex
        bpl .guard
.rts    rts

; ---- decisions: guard X is standing still --------------------------------------
        subroutine
Decide  stx who
        cmp #G_WANTOUT
        bcc .walker
        beq .wantOut
        cmp #G_ATTOP
        bne .gone
        jmp AtTop
.gone   jmp Return

.wantOut
        jsr Where
        dey
        jsr GGetTile
        tay
        lda GWalk,y
        beq .rts                ; stone above: nowhere to go
        ldx who
        ldy gRow
        dey
        tya
        jsr GRowFree
        bcc .rts
        dec guardLo,x
        lda #G_CLIMBOUT
        sta guardState,x
        ldx gCol
        ldy gRow
        lda #T_HOLE
        jmp GSetTile
.rts    rts

.walker jsr Where
        jsr GGetTile
        sta gHere
        ldx gCol
        ldy gRow
        iny
        jsr GGetTile
        sta gBelow
        ldx who
        ldy gHere
        cpy #T_HOLE
        bne .notHole
        jmp Trapped
.notHole
        lda GStay,y
        bne .held
        ldy gBelow
        lda GLand,y
        lsr
        bcs .held
        lda gCol                ; nothing under him
        sta rCol
        lda gRow
        sta rRow
        jsr Reserve
        bcc .rts
.fall   lda #NOPLAN
        sta guardPlan,x
        lda #G_FALL
        sta guardState,x
        rts

.held   lda guardLo,x
        sta guardHi,x
        lda guardState,x
        bne .ready
        inc guardState,x        ; G_READY
        lda gHere
        cmp #T_EMBER
        bne .ready
        lda guardHas,x
        bmi .ready
        lda runAcc              ; takes about half the embers he passes
        and #$10
        beq .ready
        lda edits
        cmp #MAXEDITS-2
        bcs .ready
        lda guardHas,x
        ora #$80
        sta guardHas,x
        lda #0
        sta eOn
        lda #T_EMPTY
        jmp EmberTile

.ready  lda guardPlan,x
        cmp #NOPLAN
        beq .wait
        and #$1F
        ldy gCol
        cmp gCol
        beq .there
        bcc .left
        iny
        lda #G_RIGHT
        bne .side
.left   dey
        lda #G_LEFT
.side   jmp SideStep
.wait   rts

.there  lda guardPlan,x
        asl
        bcs .down
        bpl .wait
        lda gHere               ; ---- up
        cmp #T_LADDER
        bne .lost
        ldx gCol
        ldy gRow
        dey
        bmi .lost
        jsr GGetTile
        tay
        lda GWalk,y
        beq .lost
        ldx who
        ldy gRow
        dey
        tya
        jsr GRowFree
        bcc .wait
        dec guardLo,x
        lda #0
        ldy #G_UP
        bne .vertical
.down   ldy gBelow              ; ---- down
        lda GWalk,y
        beq .lost
        lda gCol
        sta rCol
        ldy gRow
        iny
        sty rRow
        jsr Reserve
        bcc .wait
        lda #$40
        ldy #G_DOWN
        ldx gBelow
        cpx #T_LADDER
        beq .vertical
        ldy #G_FALL
.vertical
        ldx who
        sty guardState,x
        sta gHere
        lda guardPlan,x
        and #P_DETOUR
        ora gHere
        ora gCol
        sta gHere
        lda guardHas,x
        and #$80
        ora gHere
        sta guardHas,x
.lost   ldx who
        lda #NOPLAN
        sta guardPlan,x
        rts

; Start moving to column Y next door, in state A. Carry set if he does.
        subroutine
SideStep
        sta gNew
        sty rCol
        ldx rCol
        ldy gRow
        sty rRow
        jsr GGetTile
        tay
        ldx who
        lda GWalk,y
        beq .blocked
        jsr Reserve
        bcc .rts
        lda gNew
        sta guardState,x
        rts
.blocked
        lda #NOPLAN
        sta guardPlan,x
        clc
.rts    rts

; Out of the hole and standing over it: step off towards Jack, or else the other way
        subroutine
AtTop   jsr Where
        iny
        jsr GGetTile
        ldx who
        cmp #T_HOLE
        beq .open
        lda guardLo,x           ; it has closed under him
        sta guardHi,x
        lda #G_ARRIVED
        sta guardState,x
        rts
.open   lda #NOPLAN
        sta guardPlan,x
        lda guardX,x
        cmp jackX
        bcc .right
        jsr .goLeft
        bcs .rts
        jmp .goRight
.right  jsr .goRight
        bcs .rts
.goLeft ldy gCol
        dey
        lda #G_LEFT
        jmp SideStep
.goRight
        ldy gCol
        iny
        lda #G_RIGHT
        jmp SideStep
.rts    rts

; Just landed in a hole
        subroutine
Trapped lda guardHas,x
        bpl .noEmber
        ldx gCol                ; leave the ember in the space above, if that is empty
        ldy gRow
        dey
        jsr GGetTile
        cmp #T_EMPTY
        bne .noEmber
        lda edits
        cmp #MAXEDITS-2
        bcs .rts                ; no room to draw it: try again next frame
        ldx who
        lda guardHas,x
        and #$7F
        sta guardHas,x
        dec gRow
        lda #1
        sta eOn
        lda #T_EMBER
        jsr EmberTile
        inc gRow
.noEmber
        ldx who
        lda #G_TRAPPED
        sta guardState,x
        lda #TRAPTIME
        sta guardTime,x
        lda guardLo,x
        sta guardHi,x
        ldx gCol
        ldy gRow
        lda #T_PLUG
        jmp GSetTile
.rts    rts

; A destroyed guard looks for a way back in along the top row
        subroutine
Return  lda guardTime,x
        bne .rts
        lda runAcc              ; a different column every frame
        lsr
        lsr
        lsr
        cmp #COLS
        bcs .rts
        sta gCol
        sta rCol
        sec
        sbc jackCol
        bcs .pos
        eor #$FF
        adc #1
.pos    cmp #4                  ; never on top of Jack
        bcc .rts
        ldx gCol
        ldy #0
        sty rRow
        jsr GGetTile
        cmp #T_EMPTY
        bne .rts
        ldx who
        lda #0
        jsr GRowFree
        bcc .rts
        jsr Reserve
        bcc .rts
        lda gCol
        asl
        asl
        sta guardX,x
        lda #0
        sta guardY,x
        sta guardLo,x
        lda #NOPLAN
        sta guardPlan,x
        lda #G_FALL
        sta guardState,x
.rts    rts

; Column and row of guard X -> gCol, gRow, and in X, Y ready for GGetTile
        subroutine
Where   lda guardLo,x
        sta gRow
        lda guardX,x
        lsr
        lsr
        sta gCol
        tax
        ldy gRow
        rts

; Can guard `who` enter column rCol at row rRow and fall from there to wherever he lands?
; If every row on the way is free they become his (guardHi) and carry is set. Leaves X = who.
        subroutine
Reserve lda #ROWS-1             ; how far down is free of other guards?
        sta rMax
        ldy guards
        dey
.other  cpy who
        beq .next
        lda guardLo,y
        cmp rRow
        bcc .next
        sbc #1
        cmp rMax
        bcs .next
        sta rMax
.next   dey
        bpl .other
        ldy rRow
        cpy rMax
        beq .room
        bcs .no
.room   lda rCol
        clc
        adc GMapBase,y
        sta rOff
        ldx GMapPage,y
        lda PAGE,x
        ldx rOff
        lda TILEMAP,x
        tax
        lda GStay,x
        bne .landed
.down   lda INTIM               ; no time for a long drop: try again next frame
        cmp spare
        bcc .no
        beq .no
        iny
        cpy #ROWS
        beq .above
        lda rOff
        clc
        adc #COLS
        cpy #7
        beq .page
.read   sta rOff
        tax
        lda TILEMAP,x
        tax
        lda GLand,x
        beq .down
        lsr
        bcc .landed
.above  dey
.landed cpy rMax
        beq .ok
        bcs .no
.ok     ldx who
        sty guardHi,x
        sec
        rts
.no     ldx who
        clc
        rts
.page   lda PAGE+2
        lda rCol
        jmp .read

; ---- what Jack touches ---------------------------------------------------------
        subroutine
JackChecks
        lda embers              ; climbing off the top once the exit is open?
        bne .touch
        lda jackY
        bne .touch
        lda jackCol
        cmp exitCol
        bne .touch
        bit exitRow
        bpl .touch
        lda SWCHA
        and #$10
        bne .touch
        lda #LEVELOVER
        sta jackDead
        rts
.touch  ldx guards
        beq .collect
        dex
.guard  lda guardX,x
        sec
        sbc jackX
        clc
        adc #2
        cmp #5
        bcs .next
        lda guardY,x
        sec
        sbc jackY
        clc
        adc #7
        cmp #15
        bcs .next
        lda #DEADFRAMES
        sta jackDead
        rts
.next   dex
        bpl .guard
.collect
        lda edits
        cmp #MAXEDITS-2
        bcs .rts
        ldx jackCol
        stx gCol
        ldy jackRow
        sty gRow
        jsr GGetTile
        cmp #T_EMBER
        bne .exit
        dec embers
        lda #0
        sta eOn
        lda #T_EMPTY
        jmp EmberTile
.exit   lda embers              ; the exit ladder grows upwards
        bne .rts
        lda frame
        lsr
        bcs .rts
        lda exitRow
        bmi .rts
        sta gRow
        dec exitRow
        lda exitCol
        sta gCol
        ldx #1
        stx eOn
        lda #T_LADDER
        ldy #2
        bne TileLook
.rts    rts

; Put tile A at gCol, gRow and queue the background change
        subroutine
EmberTile
        ldx #4
        ldy #1
TileLook                        ; X = first background pattern, Y = step to the next two
        stx gNew
        sty rMax
        ldx gCol
        stx eCol
        ldy gRow
        sty eRow
        jsr GSetTile
        lda gNew
        jsr GQueueEdit
        lda gNew
        clc
        adc rMax
        sta gNew
        jsr GQueueEdit
        lda gNew
        clc
        adc rMax
        jmp GQueueEdit

; Tiles:       empty stone bedrock ladder rope ember false exit hole plugged
GWalk   .byte    1,  0,    0,      1,    1,   1,    1,    1,   0,   0   ; can step into
GStay   .byte    0,  0,    0,      1,    1,   0,    0,    0,   1,   0   ; holds him when he is in it
GLand   .byte    0,  1,    1,      1,    2,   0,    0,    0,   2,   1   ; falling: 1 stops above, 2 in it
