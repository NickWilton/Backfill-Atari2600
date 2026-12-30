; Screens of text, up to 12 of the status bar's small letters in a line: on the way from one place to the other, and when
; the game is over. tools/build_art.py has the words. This is only for the time between levels: it uses the cartridge RAM
; where the map goes and the guards' variables.
TXT     = $F900                 ; page 1: six columns, in each of them five bytes a line, bottom one first
TXTWIDE = 40
TEXTTOP = 15                    ; when to start drawing, on BlackFrame's timer
OVER    = 2                     ; the screens: 0 and 1 for the way into each place
tFirst  = guardX                ; the lines of this screen: from this one
tLast   = guardX+1              ; up to but not including this one
tLine   = guardX+2
tGlow   = guardX+3              ; the colour of what glows in this place
tTime   = guardX+4              ; how much longer, in steps of four frames
tBase   = guardX+5              ; where the line's characters are in TXT
tPos    = guardX+6              ; and in Strings
tChar   = guardX+7
tSwap   = guardX+8
tByte   = guardX+9
tRows   = guardX+10
tNums   = guardX+11             ; characters that the words can ask for: the status bar's 12, then the best score and its level
        if tNums+19 > guardHas+MAXGUARDS
        echo "the text needs more variables than the guards have"
        err
        endif

; Shows the screen that LIGHT asks for until its time is up, or Fire (after the tune, if there is one), Reset or Select. If one
; of them is still down from before, such as the one that has just started the game, it has to be let go of first
        subroutine
TextScreen
        jsr FarBlack            ; first of all: there isn't much time left
        lda PAGE+3
        ldx #11
.status lda TEXT,x
        sta tNums,x
        dex
        bpl .status
        inx
        ldy #BELLY0
        lda PLACE
        beq .glow
        inx
        ldy #BELLY1
.glow   sty tGlow
        lda LIGHT
        bpl .screen
        lda LEVEL
        ldy LOOPS
        ldx #1
        jsr Number
        lda PAGE+0
        ldx #4
.best   lda BEST,x
        sta tNums+12,x
        dex
        bpl .best
        lda BESTLEVEL
        ldy BESTLEVEL+1
        ldx #17
        jsr Number
        ldx #OVER
.screen lda TextTime,x
        sta tTime
        lda TextFirst+1,x
        sta tLast
        lda TextFirst,x
        sta tFirst
        sta tLine
        asl
        adc tFirst
        asl
        asl
        sta tPos
        lda #0

.line   sta tBase               ; put the characters together. That takes about three steps a line
        lda INTIM
        cmp #5
        bcs .time
        jsr FarBlack
.time   lda PAGE+1
        lda #0
        sta tChar
.char   ldy tPos
        inc tPos
        lda Strings,y
        bpl .plain
        tay
        lda tNums-$80,y
.plain  lsr                     ; two characters share the bytes of Font: which half is this one in...
        sta tByte
        lda tChar
        adc #0                  ; ...and which half does it go to?
        lsr
        ror tSwap
        lda tByte
        asl
        asl
        adc tByte
        tax
        ldy tBase
        lda #5
        sta tRows
.row    lda Font,x
        bit tSwap
        bpl .half
        asl                     ; exchange the halves
        adc #$80
        rol
        asl
        adc #$80
        rol
.half   sta tByte
        lda tChar
        lsr
        lda tByte
        bcs .right
        and #$E0
        bcc .put
.right  and #$0E
        ora TXT,y
.put    sta TXT-WP,y
        inx
        iny
        dec tRows
        bne .row
        lda tChar
        lsr
        bcc .same
        lda tBase               ; two characters make a column
        adc #TXTWIDE-1
        sta tBase
.same   inc tChar
        lda tChar
        cmp #12
        bne .char
        inc tLine
        lda tBase               ; the next line starts five bytes after this one did
        sbc #6*TXTWIDE-5        ; (carry is set)
        ldx tLine
        cpx tLast
        bne .line

.frame  jsr FarBlack
        lda PAGE+1
.top    lda INTIM
        cmp #TEXTTOP
        bne .top
        jsr DrawText
        lda SWCHB
        and #3
        eor #3
        tax
        lda PAGE+3
        lda INPT4
        bmi .noFire
        lda SNDPOS
        bne .noFire
        inx
.noFire txa                     ; X = 0: nothing is down
        beq .free
        ldx tChar               ; still 12 from putting the words together: nothing has been let go of yet
        beq .rts
.free   stx tChar
        lda frame
        and #3
        bne .frame
        dec tTime
        bne .frame
.rts    rts
TextTime .byte 28,28,255        ; just under two seconds; 17 seconds

; The number of level A (0 = the first) after Y times all of them -> tNums+X, two characters. No more than 99
        subroutine
Number  clc
        adc #1
        bcc .loops
.more   adc #LEVELS
.loops  dey
        bpl .more
        cmp #100
        bcc .fits
        lda #99
.fits   sec
.ten    iny                     ; (Y starts at -1)
        sbc #10
        bcs .ten
        adc #10
        sta tNums+1,x
        sty tNums,x
        rts

; Draws the lines, each of them as in barkernel (bar.asm) but with every byte on two scanlines
        subroutine
DrawText
        sta WSYNC
        lda #3
        jsr .copies             ; 29
        lda #0
        sta VBLANK              ; 34
        sleep 2                 ; 36
        sta RESP0               ; 39
        sta RESP1               ; 42
        lda #$E0
        sta HMP0
        lda #$F0
        sta HMP1
        lda #0
        sta tBase
        sta WSYNC
        sta HMOVE
        ldx tFirst
.line   ldy LineGap,x
.gap    sta WSYNC
        dey
        bne .gap
        stx tLine
        lda LineMove,x          ; half a character to the side, to keep every line in the middle
        sta HMP0
        sta HMP1
        lsr                     ; bit 0: it glows
        lda #HUDCOL
        bcc .plain
        lda tGlow
.plain  sta COLUP0
        sta COLUP1
        sta WSYNC
        sta HMOVE
        ldy #9
        sty hudRow
        lda tBase
        clc
        adc #4
        tay
        sta WSYNC
        sleep 3
TextRow lda TXT,y
        sta GRP0                ; 10
        lda TXT+TXTWIDE,y
        sta GRP1                ; 17
        lda TXT+2*TXTWIDE,y
        sta GRP0                ; 24
        lda TXT+5*TXTWIDE,y
        sta hudTmp              ; 31
        ldx TXT+4*TXTWIDE,y     ; 35
        lda TXT+3*TXTWIDE,y     ; 39
        ldy hudTmp              ; 42
        sta GRP1                ; 45
        stx GRP0                ; 48
        sty GRP1                ; 51
        sta GRP0                ; 54
        dec hudRow              ; 59
        bmi .end                ; 61
        lda hudRow
        lsr
        clc
        adc tBase
        tay                     ; 73
        sleep 3
        jmp TextRow                ; 79, cycle 3 of the next line
.end    samepage TextRow
        lda #0
        sta GRP0
        sta GRP1
        sta GRP0
        lda tBase
        clc
        adc #5
        sta tBase
        ldx tLine
        inx
        cpx tLast
        bne .line
        lda #2
        sta VBLANK
        lda #0
.copies sta REFP0               ; (3 is as good as 0 here)
        sta NUSIZ0
        sta NUSIZ1
        sta VDELP0
        sta VDELP1
        rts
        include "text.inc"
