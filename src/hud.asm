; Screen code that can live in a switchable bank. The status bar itself is drawn from bank 6

; Puts sprite 0 at Jack's position. Takes two scanlines.
        subroutine
PlaceJack
        lda jackFlip
        sta REFP0
        lsr                     ; 8 -> 4
        lsr                     ; 2
        eor #$FF
        sec
        adc jackX               ; mirrored shapes sit 3 pixels further right
        clc
        adc #JACKFIX
        ldy jackFlip
        beq .set
        sec
        sbc #1
.set    sec
        sta WSYNC
JackDiv sbc #15
        bcs JackDiv
        samepage JackDiv
        eor #7
        asl
        asl
        asl
        asl
        sta.w HMP0
        sta RESP0
        sta WSYNC
        sta HMOVE
        lda #0
        sleep 24
        sta HMP0
        sta HMP1
        rts
JACKFIX = MAPX+6                ; calibrated by tests/test_sprites.py
