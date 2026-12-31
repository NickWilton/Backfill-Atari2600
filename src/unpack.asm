; Unpacks a level, tile by tile, for levels.asm.
;
; The tile above and the tile to the left say most of the time what comes next, and `Guess` holds the two best guesses for each
; pair. A level is only a list of where the guess is wrong: how many guesses in a row are right, then the tile that comes
; instead, and so on. tools/build_levels.py packs the levels and works out the guesses.
lAbove  = rowJump               ; column c of the row above is at lAbove+1+c. Free while a level loads

        subroutine
LevelTile  lda #0               ; the next tile -> A
        .byte $2C               ; skips the next lda
LevelSeven lda #$02             ; the next seven bits
        .byte $2C
LevelFive  lda #$08             ; the next five bits
LevelCall                       ; A = $80: start a level
        tax
        beq .tile
        bpl .number
        sta lBits               ; no bits left
        ldx #COLS
        asl                     ; 0
.clear  sta lAbove,x
        dex
        bpl .clear
        lda PAGE+3
        lda #>Levels            ; the levels before this one take up so much
        sta ptr+1
        lda #<Levels
        ldx LEVEL
        beq .found
.skip   clc
        adc LevSize-1,x
        bcc .page
        inc ptr+1
.page   dex
        bne .skip
.found  sta ptr
.run    lda #1                  ; how many guesses in a row are right
.more   jsr .bit
        bcc .end
        jsr .bit
        rol
        bcc .more               ; always
.end    jsr .bit
        rol
        sbc #1                  ; 2, as the carry is clear
        sta lRun
        rts
.tile   ldx lCol
        lda lAbove+1,x
        asl
        asl
        asl
        ora lAbove,x            ; the tile to the left
        tay
        lda Guess,y
        dec lRun
        bpl .right
        lsr                     ; a wrong guess: is it the second one?
        lsr
        lsr
        jsr .bit
        bcs .second
        lda #$20                ; no, here is the tile
        jsr .number
.second pha
        jsr .run
        pla
.right  and #7
        ldx lCol
        sta lAbove+1,x
        rts
.number jsr .bit                ; bits until the 1 in A comes out
        rol
        bcc .number
        rts
.bit    asl lBits               ; the next bit -> carry
        bne .have
        pha
        ldx #4                  ; from bank 4
        ldy #0
        jsr FarByte
        inc ptr
        bne .same
        inc ptr+1
.same   sec
        rol                     ; a 1 comes in behind the bits: when it is all that is left, they are used up
        sta lBits
        pla
.have   rts
        include "unpack.inc"
