; Screen code that can live in a switchable bank

; ---- status bar: 48 pixels from both sprites, 10 lines ----------------------
        subroutine
DrawHud sta WSYNC
        lda #3
        sta NUSIZ0
        sta NUSIZ1
        sta VDELP0
        sta VDELP1
        lda #0
        sta REFP0
        lda #HUDCOL
        sta COLUP0
        sta COLUP1              ; 27
        sleep 9                 ; 36
        sta RESP0               ; 39
        sta RESP1               ; 42
        lda #$E0
        sta HMP0
        lda #$F0
        sta HMP1
        sta WSYNC
        sta HMOVE
        sta WSYNC
        ldy #9
        sty hudRow
        sta WSYNC
        sleep 3
HudLine lda HUD,y
        sta GRP0                ; 10
        lda HUD+10,y
        sta GRP1                ; 17
        lda HUD+20,y
        sta GRP0                ; 24
        lda HUD+50,y
        sta hudTmp              ; 31
        ldx HUD+40,y            ; 35
        lda HUD+30,y            ; 39
        ldy hudTmp              ; 42
        sta GRP1                ; 45
        stx GRP0                ; 48
        sty GRP1                ; 51
        sta GRP0                ; 54
        dec hudRow              ; 59
        sleep 14                ; 73
        ldy hudRow              ; 76
        bpl HudLine               ; 79, cycle 3 of the next line
        samepage HudLine
        lda #0
        sta GRP0
        sta GRP1
        sta GRP0
        sta NUSIZ0
        sta NUSIZ1
        sta VDELP0
        sta VDELP1
        rts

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
