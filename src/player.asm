; Jack: running, climbing, ropes, falling and digging.
; His cell is the tile his middle is on; offX and offY say how far off centre he is.

RUNSPEED   = 103                ; pixels a frame, in 256ths: ten frames a tile
CLIMBSPEED = $0134              ; scanlines a frame, 8.8: ten frames a tile
DIGFRAMES  = 12
ART_STAND  = 11
ART_CLIMB  = 33
ART_HANG   = 44
ART_DIG    = 55

stick   = tmp                   ; bit 7 right, 6 left, 5 down, 4 up
fireNew = tmp+1                 ; nonzero on the frame Fire goes down
runStep = tmp+2                 ; pixels to move this frame
climbStep = tmp+3               ; scanlines to move this frame
offX    = tmp+4                 ; -2 to 1
offY    = tmp+5                 ; -6 to 5
here    = tmp+6                 ; the tile Jack is on
below   = tmp+7                 ; and the one under it
steps   = hudRow

        subroutine
JackTick
        lda jackDead
        beq .alive
        bmi .rts0
        dec jackDead
        bne .rts0
        lda #LEVELOVER
        sta jackDead
.rts0   rts
.alive  lda SWCHA
        eor #$FF
        sta stick
        lda INPT4
        eor #$FF
        and #$80
        tax
        eor fireOld
        stx fireOld
        and fireOld
        sta fireNew
        lda digTime
        beq .free
        jmp DigTick
.free   lda runAcc
        clc
        adc #RUNSPEED
        sta runAcc
        lda #0
        rol
        sta runStep
        lda climbAcc
        clc
        adc #<CLIMBSPEED
        sta climbAcc
        lda #>CLIMBSPEED
        adc #0
        sta climbStep

        jsr FindCell
        jsr IsHeld
        bcs .held
        ; ---- falling: no steering, half as fast again
        jsr Centre
        lda frame
        and #1
        clc
        adc climbStep
        sta steps
.drop   jsr MoveDown
        jsr IsHeld
        bcs .landed
        dec steps
        bne .drop
.landed lda #ART_HANG
        sta jackArt
        rts

.held   lda fireNew
        beq .noDig
        jmp TryDig              ; and nothing else in this frame, dug or not: there is no time for a step as well
.noDig  lda climbStep
        sta steps
        lda stick
        and #$10
        beq .notUp
        jsr CanUp
        bcc .notUp
        jsr Centre
.up     jsr MoveUp
        dec steps
        beq .climbArt
        jsr CanUp
        bcs .up
        bcc .climbArt
.notUp  lda stick
        and #$20
        beq .level
        jsr CanDown
        bcc .level
        jsr Centre
.down   jsr MoveDown
        dec steps
        beq .climbArt
        jsr CanDown
        bcs .down
.climbArt
        lda jackY
        and #8
        sta jackFlip
        lda #ART_CLIMB
        sta jackArt
        rts

.level  lda stick
        and #$C0
        bne .run
        lda #ART_STAND          ; no input
        ldx here
        cpx #T_LADDER
        beq .onLad
        cpx #T_ROPE
        bne .pose
        lda #ART_HANG
        bne .pose
.onLad  ldx offY
        beq .pose
        lda #ART_CLIMB
.pose   sta jackArt
        lda jackDir
        sta jackFlip
        rts

.run    ldx #8
        asl                     ; right?
        bcc .face
        ldx #0
.face   stx jackDir
        lda offY                ; off a ladder: level up with the nearest row first
        beq .flat
        bmi .lower
.raise  dec jackY
        dec offY
        beq .climbArt
        dec steps
        bne .raise
        beq .climbArt
.lower  inc jackY
        inc offY
        beq .climbArt
        dec steps
        bne .lower
        beq .climbArt
.flat   lda runStep
        beq .runArt
        ldx jackCol
        ldy jackRow
        lda jackDir
        bne .left
        lda offX
        bmi .goR                ; still short of this tile's centre
        inx
        jsr IsOpen
        bcc .runArt
.goR    inc jackX
        bne .runArt
.left   lda offX
        beq .askL
        bpl .goL
.askL   dex
        jsr IsOpen
        bcc .runArt
.goL    dec jackX
.runArt lda here
        cmp #T_ROPE
        beq .swing
        lda jackX
        lsr
        and #3
        tax
        lda RunArt,x
        bpl .pose
.swing  lda jackX
        asl
        and #8
        sta jackFlip
        lda #ART_HANG
        sta jackArt
        rts
RunArt  .byte 0,ART_STAND,22,ART_STAND

; Cell, offsets and the two tiles that matter most
        subroutine
; One line further down. The tiles around him only change when he enters the next one
MoveDown
        inc jackY
        inc offY
        lda offY
        cmp #6
        bne .ret
FindCell
        lda jackX
        clc
        adc #2
        tax
        lsr
        lsr
        sta jackCol
        txa
        and #3
        sec
        sbc #2
        sta offX
        ldy jackY
        lda RowOf+6,y
        sta jackRow
        lda RowPart+6,y
        sec
        sbc #6
        sta offY
        ldx jackCol
        ldy jackRow
        jsr GetTile
        sta here
        ldx jackCol
        ldy jackRow
        iny
        jsr GetTile
        sta below
.ret    rts

; Carry set if something is holding Jack up
        subroutine
IsHeld  lda here
        cmp #T_LADDER
        beq .yes
        ldx offY
        bmi .no                 ; above the middle of an open tile
        bne .between
        cmp #T_ROPE
        beq .yes
        ldx below
        lda Holds,x
        bne .yes
.no     clc
        rts
.between
        ldx below
        cpx #T_LADDER
        beq .yes
        lda Solid,x
        beq .no
        lda jackY               ; a hole closed under his feet: pushed back up
        sec
        sbc offY
        sta jackY
        lda #0
        sta offY
.yes    sec
        rts

; Carry set if Jack can climb up from here
        subroutine
CanUp   lda jackY
        beq .no
        lda offY
        bne .yes                ; partway along a ladder already
        lda here
        cmp #T_LADDER
        bne .no
        ldx jackCol
        ldy jackRow
        dey
        jmp IsOpen
.yes    sec
        rts
.no     clc
        rts

; Carry set if Jack can climb down or let go
        subroutine
CanDown lda offY
        bmi .yes
        ldx below
        lda Solid,x
        bne .no
.yes    sec
        rts
.no     clc
        rts

; One pixel towards the middle of the column
        subroutine
Centre  lda offX
        beq .done
        bmi .right
        dec jackX
        rts
.right  inc jackX
.done   rts

; ---- digging ----------------------------------------------------------------
; Carry set if a dig has started
        subroutine
TryDig  lda offY
        bne .no
        lda jackDir
        sta digSide
        lda stick
        and #$20
        beq .side
        jsr CanDown             ; Down with nowhere to go means "behind me"
        bcs .side
        lda digSide
        eor #8
        sta digSide
.side   ldx jackCol
        inx
        lda digSide
        beq .right
        dex
        dex
.right  stx digCol
        ldy jackRow
        iny
        sty digRow
        jsr GetTile             ; anything off the map reads as bedrock
        cmp #T_STONE
        bne .no
        ldx digCol
        ldy jackRow
        jsr GetTile
        tax
        lda Clear,x
        beq .no
        ldx guards              ; nor under a guard, or one falling towards that space
        beq .noGuard
        dex
.guard  lda digCol
        asl
        asl
        sbc guardX,x            ; (carry is clear: one too many)
        clc
        adc #4
        cmp #7
        bcs .nextG
        lda jackRow
        cmp guardLo,x
        bcc .nextG
        lda guardHi,x
        cmp jackRow
        bcs .no
.nextG  dex
        bpl .guard
.noGuard
        lda PAGE+0
        ldx #MAXHOLES-1
.slot   lda HOLET,x
        beq .found
        dex
        bpl .slot
.no     jmp Refused
.found  lda #DIGFRAMES
        sta digTime
        lda jackCol
        asl
        asl
        sta jackX
        lda #ART_DIG
        sta jackArt
        lda digSide
        sta jackFlip
        sec
        rts

        subroutine
DigTick dec digTime
        beq .through
        ldy digTime
        lda DigCourse,y
        bmi .rts
        ldx digCol
        stx eCol
        ldx digRow
        stx eRow
        ldx #0
        stx eOn
        jmp QueueEdit
.rts    rts
.through
        ldx digCol
        ldy digRow
        lda #T_HOLE
        jsr SetTile
        lda PAGE+0
        ldx #MAXHOLES
.slot   dex
        lda HOLET,x
        bne .slot
        lda #HOLETICKS
        sta HOLET-WP,x
        lda digCol
        sta HOLEC-WP,x
        lda digRow
        sta HOLER-WP,x
        rts
; Which background pattern goes at each point of the dig, from the top down
DigCourse .byte $FF,$FF,6,$FF,$FF,4,$FF,$FF,2,$FF,$FF,0

