; Reading and changing the map, and the holes in it.

; What each tile does:   empty stone bedrock ladder rope ember false exit hole
Solid   .byte                0,  1,    1,     0,    0,   0,    0,    0,   0
Holds   .byte                0,  1,    1,     1,    0,   0,    0,    0,   0   ; stands on
Clear   .byte                1,  0,    0,     0,    0,   0,    0,    1,   1   ; can dig under

MapPage .byte 1,1,1,1,1,1,1,2,2,2,2,2,2,2
MapBase .byte 0,28,56,84,112,140,168,0,28,56,84,112,140,168
RowTop  .byte 0,12,24,36,48,60,72,84,96,108,120,132,144,156

; Tile at column X, row Y -> A. Off the top is empty, off any other edge is bedrock.
        subroutine
GetTile cpx #COLS
        bcs .wall
        cpy #ROWS
        bcs .edge
        txa
        adc MapBase,y           ; carry is clear
        ldx MapPage,y
        ldy PAGE,x
        tax
        lda TILEMAP,x
        rts
.edge   cpy #$FF
        beq .sky
.wall   lda #T_BED
        rts
.sky    lda #T_EMPTY
        rts

; Carry set if the tile at X, Y can be entered
        subroutine
IsOpen  jsr GetTile
        tax
        lda Solid,x
        eor #1
        lsr
        rts

; Put tile A at column X, row Y
        subroutine
SetTile sta eVal
        txa
        clc
        adc MapBase,y
        ldx MapPage,y
        ldy PAGE,x
        tax
        lda eVal
        sta TILEMAP-WP,x
        rts

; ---- background edits -------------------------------------------------------
; The picture memory is hidden while game code runs, so changes wait in a short list
; that ApplyEdits works through before the next picture.
eCol    = ptr
eRow    = ptr+1
eOn     = ptr2
eVal    = ptr2+1

; Queue pattern A of tile eCol, eRow to be lit (eOn = 1) or cleared (0)
        subroutine
QueueEdit
        asl
        asl
        ldx eCol
        clc
        adc TileReg,x
        tay
        lda PAGE+0
        ldx edits
        lda #ROWS-1
        sec
        sbc eRow
        clc
        adc PatLo,y
        sta EDLO-WP,x
        lda PatHi,y
        sta EDHI-WP,x
        ldy eCol
        lda eOn
        beq .off
        lda TileBit,y
        sta EDOR-WP,x
        lda #$FF
        bne .and
.off    sta EDOR-WP,x
        lda TileBit,y
        eor #$FF
.and    sta EDAND-WP,x
        inc edits
        rts
TileReg .byte 0,0,0,0,0,0, 1,1,1,1,1,1,1,1, 2,2,2,2,2,2,2,2, 3,3,3,3,3,3
TileBit .byte $20,$10,$08,$04,$02,$01
        .byte $01,$02,$04,$08,$10,$20,$40,$80
        .byte $80,$40,$20,$10,$08,$04,$02,$01
        .byte $01,$02,$04,$08,$10,$20

; ---- holes --------------------------------------------------------------------
; Each hole is looked at every other frame. HOLET counts down; 0 means unused.
HOLETICKS = 150                 ; five seconds
FILL3   = 24                    ; the last second: courses return from the bottom up
FILL2   = 16
FILL1   = 8

        subroutine
HoleTick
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
        cmp #MAXEDITS-1         ; list nearly full: leave this hole for its next turn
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
        cpy #MAXEDITS-1
        bcs .next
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
DEADFRAMES = 60
