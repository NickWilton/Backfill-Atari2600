; Two voices. Voice 0 plays effects and tunes, voice 1 footsteps, the boiler pulse and the second part
; of tunes. A sound is a run of notes ending in a zero; a tick is two frames.

        subroutine
SoundTick
        ldx #1
.voice  ldy SNDPOS,x
        beq .quiet
        lda SNDLEFT,x
        beq .next
        sec
        sbc #1
        sta SNDLEFT-WP,x
        bpl .play
.next   iny
        lda NoteCV,y
        bne .more
        tay
.more   tya
        sta SNDPOS-WP,x
        beq .quiet
        lda NoteF,y
        lsr
        lsr
        lsr
        lsr
        lsr
        sta SNDLEFT-WP,x
.play   lda NoteCV,y
        sta AUDV0,x             ; the chip ignores the high bits
        lsr
        lsr
        lsr
        lsr
        sta AUDC0,x
        lda NoteF,y
        sta AUDF0,x
        dex
        bpl .voice
        rts
.quiet  lda #0
        sta AUDV0,x
        dex
        bpl .voice
        rts

; Starts sound Y on voice 0 unless something more important is playing. Keeps X.
Play    tya
        cmp SNDPOS
        bcc .less
        sta SNDPOS-WP
        lda #0
        sta SNDLEFT-WP
.less   rts
