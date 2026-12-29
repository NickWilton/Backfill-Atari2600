; Unpacks a level into the tile map and the background tables.

; Which line patterns each tile lights: bit n = pattern n
TileLines
        .byte $00               ; empty
        .byte $55               ; stone
        .byte $7F               ; bedrock
        .byte $2A               ; ladder
        .byte $02               ; rope
        .byte $70               ; ember
        .byte $55               ; false stone looks like stone
        .byte $00               ; exit ladder, hidden
; Each column's register (0 PF1 left, 1 PF2 left, 2 PF2 right, 3 PF1 right) and bit
ColReg  .byte 0,0,0,0,0,0, 1,1,1,1,1,1,1,1, 2,2,2,2,2,2,2,2, 3,3,3,3,3,3
ColBit  .byte $20,$10,$08,$04,$02,$01
        .byte $01,$02,$04,$08,$10,$20,$40,$80
        .byte $80,$40,$20,$10,$08,$04,$02,$01
        .byte $01,$02,$04,$08,$10,$20

lRow    = tmp
lCol    = tmp+1
lByte   = tmp+2
lBits   = tmp+3
lMask   = tmp+4
lSlot   = tmp+5
lCell   = tmp+6                 ; index into the tile map page

        subroutine
LoadLevel
        lda #<LevelTest
        sta ptr
        lda #>LevelTest
        sta ptr+1
        lda #0
        sta lRow
        sta lBits
        sta lCell
.row    lda PAGE+0
        lda #0
        ldx #27
        stx lCol
.wipe   sta ROWBUF-WP,x
        dex
        bpl .wipe
        inx
        stx lCol
.tile   jsr NextTile            ; A = tile
        ldx lRow
        ldy RowPage,x
        ldx PAGE,y
        ldx lCell
        sta TILEMAP-WP,x
        inc lCell
        ldx PAGE+0
        tax
        lda TileLines,x
        sta lMask
        ldx lCol
        lda ColReg,x
        sta lSlot
.lines  lsr lMask
        bcc .next
        ldy lSlot
        lda ROWBUF,y
        ora ColBit,x
        sta ROWBUF-WP,y
.next   lda lSlot
        clc
        adc #4
        sta lSlot
        lda lMask
        bne .lines
        inc lCol
        lda lCol
        cmp #COLS
        bne .tile
        jsr StoreRow
        inc lRow
        lda lRow
        cmp #7
        bne .same
        ldx #0
        stx lCell
.same   cmp #ROWS
        bne .row
        rts

RowPage .byte 1,1,1,1,1,1,1,2,2,2,2,2,2,2

; Next 3 bits of the level -> A
        subroutine
NextTile
        lda #0
        ldx #3
.bit    dec lBits
        bpl .have
        pha
        ldy #0
        lda (ptr),y
        sta lByte
        inc ptr
        bne .noc
        inc ptr+1
.noc    lda #7
        sta lBits
        pla
.have   asl lByte
        rol
        dex
        bne .bit
        rts

        include "levels.inc"
