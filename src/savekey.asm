; The best score on a SaveKey, or on the same memory in an AtariVox, in the right controller port: a 24LC256, which talks I2C.
; Pin 4 of the port is the clock and pin 3 the data. The clock is driven through SWCHA. The data line is only ever pulled low or
; let go, through SWACNT: its bit in SWCHA is always 0. All other lines stay inputs.
; Uses tmp. Page 0 has the score.
KEYADDR = $3000                 ; NOT FOR A RELEASE: this part is free for anybody to try things out. See the design, 2026-12-30-savekey
KEYSIZE = 9                     ; BEST, which has the level too, and a check. They must not cross into another 64 bytes
KEYCLOCK = 8
KEYDATA = 4
KEYSEED = $5A                   ; so that a key full of zeros doesn't pass
KEYCHECK = BEST+KEYSIZE-1       ; (HOME: free between levels)
        if (KEYADDR & 63) > 64-KEYSIZE || KEYCHECK != HOME
        err
        endif

; At power-on. No key, or none with a score that makes sense: no best score yet, and TEXT has level 1 and no points
        subroutine
KeyLoad lda PAGE+0
        jsr KeyFind
        bcs .none
        jsr KeyStop
        lda #$A1                ; read
        jsr KeyStart
        ldx #0
.byte   cpx #KEYSIZE-1          ; the last one isn't acknowledged: enough
        lda #$FF
        jsr KeyByte
        sta BEST-WP,x
        inx
        cpx #KEYSIZE
        bne .byte
.none   jsr KeyStop
        jsr KeySum
        cmp KEYCHECK
        bne CopyBest
        ldx #4
.digit  lda BEST+3,x
        cmp #10
        bcs CopyBest
        dex
        bpl .digit
        rts
; What is on show -> BEST. Page 0 is selected afterwards
CopyBest
        ldx #7
.char   lda PAGE+3
        lda TEXT+1,x
        ldy PAGE+0
        sta BEST-WP,x
        dex
        bpl .char
        rts

; At the end of every game. Puts the number of the level he got to on show, with all the times that they have been finished. If the game
; began on level 1 and the score is better than the best one, then it is the new best, and goes to the key: that takes a black frame.
; Page 3 is selected, before and after
        subroutine
KeepBest
        lda LEVEL
        ldy LOOPS
        ldx #1
        jsr Number
        lda tNums+1
        sta TEXT+1-WP
        lda tNums+2
        sta TEXT+2-WP
        lda START
        bne .done
        ldx #4                  ; BEST minus the score, from the last digit to the first
        sec
.digit  lda PAGE+3
        lda TEXT+4,x
        sta tmp
        lda PAGE+0
        lda BEST+3,x
        sbc tmp
        dex
        bpl .digit
        bcs .done
        jsr FarBlack4
        jsr CopyBest
        jsr KeySum
        sta KEYCHECK-WP
        jsr KeyFind
        bcs .none
        ldx #0
.byte   lda BEST,x
        jsr KeySend
        inx
        cpx #KEYSIZE
        bne .byte
.none   jsr KeyStop             ; now it writes them down, which takes it 5 ms
.done   lda PAGE+3
        rts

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

; Goes to KEYADDR. Carry set: there is no key
KeyFind lda #$A0                ; write
        jsr KeyStart
        bcs .gone
        lda #>KEYADDR
        jsr KeySend
        lda #<KEYADDR
        jmp KeySend
.gone   rts

; Data down while the clock is high: the beginning. Then sends A. Stella knows a game for the SaveKey by these four instructions
KeyStart
        tax
        lda #KEYCLOCK
        sta SWCHA
        lda #KEYCLOCK+KEYDATA
        sta SWACNT
        txa
; Sends A. Carry clear: the key has got it
KeySend sec
; Nine clocks: sends A and then the carry, and listens at the same time. Returns the byte that was on the line in A, and the
; ninth bit in the carry. To receive, send $FF. Keeps X
        subroutine
KeyByte sta tmp
        ldy #9
.bit    lda #0
        sta SWCHA               ; clock down
        rol tmp                 ; the next bit goes out, and what came in last takes its place
        lda #KEYCLOCK+KEYDATA
        bcc .low
        lda #KEYCLOCK           ; a 1 is sent by letting go
.low    sta SWACNT
        lda #KEYCLOCK
        sta SWCHA               ; clock up
        lda SWCHA
        lsr
        lsr
        lsr                     ; the data line -> carry
        dey
        bne .bit
        lda tmp
        rts

; The rest goes where there is a gap between the far calls
        mac keyrest
; The check -> A
        subroutine
KeySum  lda #KEYSEED
        ldx #KEYSIZE-2
        clc
.add    adc BEST,x
        dex
        bpl .add
        rts

; Data up while the clock is high: the end. And all lines are inputs again
KeyStop lda #0
        sta SWCHA
        lda #KEYCLOCK+KEYDATA
        sta SWACNT
        lda #KEYCLOCK
        sta SWCHA
        lda #0
        sta SWACNT
KeyDone rts
        endm
