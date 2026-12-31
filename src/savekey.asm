; The best score on a SaveKey, or on the same memory in an AtariVox, in the right controller port: a 24LC256, which talks I2C.
; Pin 4 of the port is the clock and pin 3 the data. The clock is driven through SWCHA. The data line is only ever pulled low or
; let go, through SWACNT: its bit in SWCHA is always 0. All other lines stay inputs.
; Uses tmp. Page 0 has the score.
KEYADDR = $3000                 ; NOT FOR A RELEASE: this part is free for anybody to try things out. See the design, 2026-12-30-savekey
KEYSIZE = 9                     ; BEST, which has the level too, and a check. They must not cross into another 64 bytes
KEYCLOCK = 8
KEYDATA = 4
KEYSEED = $C3                   ; so that a key full of zeros doesn't pass, nor scores from when the characters had other codes ($5A, $A5)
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
        bne .digit
        lda BEST+3              ; the first one can be a letter
        cmp #CH_TOP+1
        bcs CopyBest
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

; At the end of every game. If it began on level 1 and is better than the best one, then it is the new best, and goes to the key: that
; takes a black frame. With the same score (it ends at T9999) the later round or level is better. Leaves the letter of the round
; in TEXT+3, where it is in BEST too. Page 3 is selected, before and after
        subroutine
KeepBest
        lda TEXT                ; the letter goes where the space is, to be kept with the rest
        sta TEXT+3-WP
        lda START
        bne .done
        ldy #7                  ; BEST minus the score with the level, from the digit that counts least to the one that counts most
        sec
.digit  ldx Order,y
        lda PAGE+3
        lda TEXT+1,x
        sta tmp
        lda PAGE+0
        lda BEST,x
        sbc tmp
        dey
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

Order   .byte 3,4,5,6,7,2,0,1   ; the score, the round, the level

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
