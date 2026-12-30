; Unpacks a level, tile by tile, for levels.asm.
;
; The tile above and the tile to the left say most of the time what comes next, and `Guess` holds the best guess for each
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
        lda #0
.clear  sta lAbove,x
        dex
        bpl .clear
        lda PAGE+3
        ldx LEVEL
        lda LevLo,x
        sta ptr
        lda LevHi,x
        sta ptr+1
.run    lda #1                  ; how many guesses in a row are right
.more   jsr .bit
        bcc .end
        jsr .bit
        rol
        bcc .more               ; always
.end    jsr .bit
        rol
        sec
        sbc #2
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
        lda #$20                ; a wrong guess: here is the tile
        jsr .number
        pha
        jsr .run
        pla
.right  ldx lCol
        sta lAbove+1,x
        rts
.number jsr .bit                ; bits until the 1 in A comes out
        rol
        bcc .number
        rts
.bit    asl lBits               ; the next bit -> carry
        bne .have
        pha
        ldx #4                  ; from which bank? The levels in bank 5 have addresses from $B000 on, which is the same to
        bit ptr+1               ; the console as $F000
        bvs .four
        inx
.four   ldy #0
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
