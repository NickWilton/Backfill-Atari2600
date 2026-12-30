; Jack's side of the map, and the holes in it.
        mapreading A
        mapwriting A
GetTile = AGetTile
SetTile = ASetTile
QueueEdit = AQueueEdit

; What each tile does:   empty stone bedrock ladder rope ember false exit hole plugged
Solid   .byte                0,  1,    1,     0,    0,   0,    0,    0,   0,   1
Holds   .byte                0,  1,    1,     1,    0,   0,    0,    0,   0,   1   ; stands on
Clear   .byte                1,  0,    0,     0,    0,   0,    0,    1,   1,   0   ; can dig under

; Carry set if the tile at X, Y can be entered
        subroutine
IsOpen  jsr GetTile
        tax
        lda Solid,x
        eor #1
        lsr
        rts

; ---- holes --------------------------------------------------------------------
; Each hole is looked at every other frame. HOLET counts down; 0 means unused.
HOLETICKS = 150                 ; five seconds
HOLEEDITS = 1                   ; holes redrawn in one frame. With two, frames in which much else happened ran long
FILL3   = 24                    ; the last second: courses return from the bottom up
FILL2   = 16
FILL1   = 8

        subroutine
HoleTick
        lda #$FF
        sta closedHole
        lda frame
        and #1
        tax
.hole   lda PAGE+0
        lda HOLET,x
        beq .next
        sec
        sbc #1
        beq .close
        ldy #6
        cmp #FILL3
        beq .fill
        ldy #4
        cmp #FILL2
        beq .fill
        ldy #2
        cmp #FILL1
        beq .fill
.store  sta HOLET-WP,x
.next   inx
        inx
        cpx #MAXHOLES
        bcc .hole
        rts
.fill   pha
        lda edits
        cmp #HOLEEDITS          ; enough for one frame: leave this hole for its next turn
        pla
        bcs .next
        sta HOLET-WP,x
        stx holeNow
        jsr HoleCell
        tya
        jsr QueueEdit
        ldx holeNow
        bpl .next
.close  ldy edits
        cpy #HOLEEDITS
        bcs .next
        ldy closedHole          ; one a frame, so the guards can be told about it
        bpl .next
        stx closedHole
        sta HOLET-WP,x
        stx holeNow
        jsr HoleCell
        lda #0
        jsr QueueEdit
        ldx eCol
        ldy eRow
        lda #T_STONE
        jsr SetTile
        lda eRow
        cmp jackRow
        bne .safe
        lda eCol
        sec
        sbc jackCol
        beq .caught
        cmp #1                  ; right beside it: make sure he isn't overlapping
        beq .nudge
        cmp #$FF
        bne .safe
.nudge  lda jackCol
        asl
        asl
        sta jackX
.safe   ldx holeNow
        bpl .next
.caught lda jackDead
        bne .safe
        lda #DEADFRAMES
        sta jackDead
        bne .safe

HoleCell
        lda HOLEC,x
        sta eCol
        lda HOLER,x
        sta eRow
        lda #1
        sta eOn
        rts
