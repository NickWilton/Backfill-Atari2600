; The rest of LookAhead (sound.asm), in the bank with the notes: the bass and the melody of step mStep of bar mBar.
; Bank 0 jumps to ToTunes, which carries on here, and gets the program back at FromTunes, without using the stack.
        subroutine
LookUp  lda #<Bars
        sta mPtr
        ldx #0
        clc
.part   ldy mBar
        lda SongBars,y          ; which bar, with its two digits swapped. The melody follows, 32 further on
        and #$0F
        adc #>Bars              ; (carry is clear)
        sta mPtr+1
        lda SongBars,y
        and #$F0
        ora mStep
        tay
        lda (mPtr),y
        sta COMING-WP,x
        lda mBar
        adc #32
        sta mBar
        inx
        cpx #2
        bne .part
        stx READY-WP
        jmp FromTunes
