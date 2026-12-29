; Two voices, updated every other frame.
;   Voice 0: effects and tunes, and under them the theme's bass and drums.
;   Voice 1: the theme's melody. Without the theme (right difficulty switch at A): footsteps, the
;            boiler pulse and the second part of tunes.
; An effect is a run of notes ending in a zero; a tick is two frames. The theme is 512 steps long:
; tools/build_sound.py holds the notes.
STEPFRAMES = 8                  ; TEMPO: normally, and once the exit is open. Even numbers only
FASTSTEPS  = 6
mPtr    = ptr2                  ; scratch: the level loader, which keeps the theme going, needs tmp
mBar    = hudRow
mStep   = saveS
FETCHTIME  = 6                  ; timer steps the look-ahead needs

        subroutine
SoundTick
        lda SWCHB
        bmi .off
        lda jackDead            ; silence while Jack is caught, and while a tune is playing
        beq .alive
        bpl .off
.alive  lda SNDPOS
        cmp #SND_CAUGHT
        bcc .on
.off    lda #$FF                ; next time it starts from the top
        sta STEPNO-WP
        lda #16
        sta HALF-WP
        lda frame
        sta NEXTSTEP-WP
        lda #0
        sta READY-WP
        sta NOTE-WP
        sta NOTE+1-WP
        beq .voices
.on     ldx #1
.older  ldy AGE,x
        cpy #7
        bcs .old
        iny
        tya
        sta AGE-WP,x
.old    dex
        bpl .older
        lda READY
        beq .voices
        lda frame               ; is the next step due? If this comes late, the one after is on time
        sec
        sbc NEXTSTEP
        cmp #256-STEPFRAMES
        bcs .voices
        cmp #2*STEPFRAMES       ; far too late, after a pause: carry on from now
        lda frame
        bcs .from
        lda NEXTSTEP
.from   clc
        adc TEMPO
        sta NEXTSTEP-WP
        ldx #1                  ; looked up earlier, so that it starts on the beat
.take   lda COMING,x
        beq .ring
        sta NOTE-WP,x
        lda #0
        sta AGE-WP,x
.ring   dex
        bpl .take
        lda #0
        sta READY-WP

.voices ldx #1
.voice  ldy SNDPOS,x
        beq .theme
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
        beq .theme
        lda NoteF,y
        lsr
        lsr
        lsr
        lsr
        lsr
        sta SNDLEFT-WP,x
.play   lda NoteF,y
        sta AUDF0,x             ; the chip ignores the high bits
        lda NoteCV,y
        tay
        lsr
        lsr
        lsr
        lsr
        sta AUDC0,x
        tya
.volume sta AUDV0,x
        dex
        bpl .voice
        jmp LookAhead

.theme  lda NOTE,x              ; loud, tone (2 bits), pitch (5 bits)
        beq .volume
        sta AUDF0,x
        lsr
        lsr
        lsr
        lsr
        lsr
        and #3
        tay
        lda Tones,y
        sta AUDC0,x
        tya
        asl
        asl
        asl
        ora AGE,x
        tay
        lda NOTE,x
        asl                     ; carry: two louder
        lda Volume,y
        beq .volume
        bcc .volume
        adc #1
        bne .volume

; Looks up the next step's notes, if there is time
        subroutine
LookAhead
        lda READY
        bne .rts
        lda INTIM
        bmi .rts
        cmp #FETCHTIME
        bcc .rts
        ldx STEPNO
        inx
        stx STEPNO-WP
        bne .half
        lda HALF
        eor #16
        sta HALF-WP
.half   txa
        lsr
        lsr
        lsr
        lsr
        ora HALF
        sta mBar               ; bar 0-31
        lda #<Bars
        sta mPtr
        ldx #0
.part   ldy mBar
        lda BassBars,y          ; TuneBars follows, 32 further on
        asl
        asl
        asl
        asl
        tay
        lda #>Bars
        adc #0
        sta mPtr+1
        lda STEPNO
        and #15
        sta mStep
        tya
        ora mStep
        tay
        lda (mPtr),y
        sta COMING-WP,x
        lda mBar
        clc
        adc #32
        sta mBar
        inx
        cpx #2
        bne .part
        stx READY-WP
.rts    rts
