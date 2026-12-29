; Tile routines and tables that several banks need. {1} is put in front of every name.
        mac mapreading
{1}MapPage .byte 1,1,1,1,1,1,1,2,2,2,2,2,2,2,2
{1}MapBase .byte 0,28,56,84,112,140,168,0,28,56,84,112,140,168,196
{1}RowTop  .byte 0,12,24,36,48,60,72,84,96,108,120,132,144,156,168

; Tile at column X, row Y -> A. Off the top is empty, off any other edge is bedrock.
{1}GetTile
        cpx #COLS
        bcs .wall
        cpy #ROWS
        bcs .edge
        txa
        adc {1}MapBase,y        ; carry is clear
        ldx {1}MapPage,y
        ldy PAGE,x
        tax
        lda TILEMAP,x
        and #TILE
        rts
.edge   cpy #$FF
        beq .sky
.wall   lda #T_BED
        rts
.sky    lda #T_EMPTY
        rts
        endm

        mac mapwriting
; Put tile A at column X, row Y
{1}SetTile
        sta eVal
        txa
        clc
        adc {1}MapBase,y
        ldx {1}MapPage,y
        ldy PAGE,x
        tax
        lda eVal
        sta TILEMAP-WP,x
        rts

; Queue pattern A of tile eCol, eRow to be lit (eOn = 1) or cleared (0). The picture memory is
; hidden while game code runs, so ApplyEdits makes the changes before the next picture.
{1}QueueEdit
        asl
        asl
        ldx eCol
        clc
        adc {1}TileReg,x
        tay
        lda PAGE+0
        ldx edits
        lda #ROWS-1
        sec
        sbc eRow
        clc
        adc {1}PatLo,y
        sta EDLO-WP,x
        lda {1}PatHi,y
        sta EDHI-WP,x
        ldy eCol
        lda eOn
        beq .off
        lda {1}TileBit,y
        sta EDOR-WP,x
        lda #$FF
        bne .and
.off    sta EDOR-WP,x
        lda {1}TileBit,y
        eor #$FF
.and    sta EDAND-WP,x
        inc edits
        rts
{1}TileReg .byte 0,0,0,0,0,0, 1,1,1,1,1,1,1,1, 2,2,2,2,2,2,2,2, 3,3,3,3,3,3
{1}TileBit .byte $20,$10,$08,$04,$02,$01
        .byte $01,$02,$04,$08,$10,$20,$40,$80
        .byte $80,$40,$20,$10,$08,$04,$02,$01
        .byte $01,$02,$04,$08,$10,$20
        endm

        mac rowfree
; Carry set if no other guard owns row A. Keeps X.
{1}RowFree
        sta rRow
        ldy guards
        dey
.other  cpy who
        beq .next
        lda guardHi,y
        cmp rRow
        bcc .next
        lda rRow
        cmp guardLo,y
        bcs .taken
.next   dey
        bpl .other
        sec
        rts
.taken  clc
        rts
        endm
eCol    = ptr
eRow    = ptr+1
eOn     = ptr2
eVal    = ptr2+1
