; Everything around the game itself: title, lives, score, switches, status bar text and what happens
; between levels. Tick runs once a frame, below the picture. Between runs when a level has to be
; loaded, draws its own frames, and leaves the game set up for the loader.

LEVELS     = 24
TICKTIME   = 8                  ; the longest of Tick's three jobs, in 64-cycle timer steps
STARTLIVES = 3
MAXLIVES   = 9
PULSESLOW  = 23                 ; boiler pulse: events between beats, 15 events a second
PULSEFAST  = 4                  ; when a hole is about to close
SOONTICKS  = 75                 ; that is, within 2.5 seconds
FULLROWS   = 60                 ; lines in the title's strata
BLANKLINES = 170                ; above the status bar
TITLEREST  = 31                 ; the same, below the title's strata

        subroutine
Tick    lda INTIM
        bmi .rts
        cmp #5
        bcc .rts
        lda PAGE+3
        jsr Pressed
        beq .noSwitch
        lsr
        lda #RESTART
        bcs .leave
        lda #QUIT
.leave  sta jackDead            ; the main loop goes to Between
        jmp .silent
.noSwitch
        lda SWCHB               ; the colour switch pauses
        and #PAUSED
        eor #PAUSED
        sta tmp
        lda hold
        and #$FF-PAUSED
        ora tmp
        sta hold
        and #PAUSED
        beq .running
.silent lda #0
        sta AUDV0
        sta AUDV1
        beq .done
.running
        lda hold                ; a level starts with the first move
        and #WAITMOVE
        beq .playing
        lda SWCHA
        and #$F0
        eor #$F0
        bne .begin
        bit INPT4
        bmi .playing
.begin  lda hold
        and #$FF-WAITMOVE
        sta hold
.playing
        lda INTIM               ; no time: whatever was due waits for its next turn
        bmi .done
        cmp #TICKTIME
        bcc .done
        lda frame               ; sound every other frame, the rest every fourth
        lsr
        bcs .odd
        jsr SoundTick
        jmp .done
.odd    lsr
        bcs .bar
        jsr Events
        jmp .done
.bar    jsr BarColumn
.done   lda PAGE+0
.rts    rts

; A = switches that have just been pressed: bit 0 Reset, bit 1 Select. Z set if none.
Pressed lda SWCHB
        and #3
        tax
        eor #3
        and OLDSW
        stx OLDSW-WP
        rts

; ---- what has happened since the last look: score and sounds ------------------
        subroutine
Events  lda embers
        cmp OLDEMB
        beq .noEmber
        sta OLDEMB-WP
        bcs .noEmber            ; more than before: a new level
        ldy #SND_EMBER
        tax
        bne .ember
        ldy #SND_EXIT
.ember  jsr Play
        lda #5
        ldx #7                  ; 50 points
        jsr AddScore
.noEmber
        ldx #MAXGUARDS-1
.guard  lda guardState,x
        cmp OLDSTATE,x
        beq .next
        sta OLDSTATE-WP,x
        ldy #SND_TRAP
        cmp #G_TRAPPED
        beq .play
        cmp #G_GONE
        bne .next
        stx tmp
        lda #1
        ldx #6                  ; 100 points
        jsr AddScore
        ldx tmp
        ldy #SND_CRUSH
.play   jsr Play
.next   dex
        bpl .guard
        ldy OLDDEAD
        lda jackDead
        sta OLDDEAD-WP
        beq .alive
        cpy #0
        bne .alive
        ldy #SND_CAUGHT
        jsr Play
.alive  ldy OLDDIG
        lda digTime
        sta OLDDIG-WP
        beq .noDig
        cpy #0
        bne .noDig
        ldy #SND_DIG
        jsr Play
.noDig  lda hold
        bne .rts
        lda jackY               ; a footstep every tile along, or 8 lines up or down
        lsr
        clc
        adc jackX
        and #$FC
        cmp OLDSTEP
        beq .noStep
        sta OLDSTEP-WP
        lda #SND_STEP
        bne .voice1
.noStep lda frame               ; look at one hole at a time
        lsr
        lsr
        and #15
        cmp #MAXHOLES
        bcs .noHole
        tax
        lda PAGE+0
        ldy HOLET,x
        lda PAGE+3
        tya
        beq .noHole
        cmp #SOONTICKS
        bcs .noHole
        lda #4                  ; beats
        sta SOON-WP
        lda PULSE
        cmp #PULSEFAST+1
        bcc .noHole
        lda #PULSEFAST
        sta PULSE-WP
.noHole ldx PULSE
        dex
        bpl .wait
        ldx #PULSESLOW
        ldy SOON
        beq .beat
        ldx #PULSEFAST
        dey
        sty SOON-WP
.beat   stx PULSE-WP
        lda #SND_PULSE
.voice1 ldx SNDPOS+1
        bne .rts
        sta SNDPOS+1-WP
.rts    rts
.wait   stx PULSE-WP
        rts

; Adds A to digit X of the score and carries. Stops at 99999.
        subroutine
AddScore
        sta tmp+1
.digit  lda TEXT,x
        clc
        adc tmp+1
        cmp #10
        bcc .fits
        sbc #10
        sta TEXT-WP,x
        lda #1
        sta tmp+1
        dex
        cpx #3
        bne .digit
        lda #9
        ldx #8
.nines  sta TEXT-WP,x
        dex
        cpx #3
        bne .nines
        beq .redraw
.fits   sta TEXT-WP,x
.redraw lda #6
        sta DIRTY-WP
        rts

; ---- status bar ----------------------------------------------------------------
; Draws one of its six columns, two characters, if any are out of date
        subroutine
BarColumn
        ldx DIRTY
        beq .rts
        dex
        stx DIRTY-WP
        txa
        asl
        sta tmp+2
        tay
        ldx TEXT,y
        lda Times5,x
        sta tmp
        ldx TEXT+1,y
        lda Times5,x
        sta tmp+1
        tya
        asl
        asl
        adc tmp+2               ; column * 10 (carry is clear)
        tay
        lda #5
        sta tmp+3
        lda PAGE+0
.row    ldx tmp
        lda GlyphL,x
        ldx tmp+1
        ora GlyphR,x
        sta HUD-WP,y
        iny
        sta HUD-WP,y
        iny
        inc tmp
        inc tmp+1
        dec tmp+3
        bne .row
        lda PAGE+3
.rts    rts

; Shows level X (0 = the first) and draws the whole bar. About 2000 cycles.
        subroutine
ShowLevel
        inx
        txa
        ldx #0
.tens   cmp #10
        bcc .ones
        sbc #10
        inx
        bne .tens
.ones   sta TEXT+2-WP
        stx TEXT+1-WP
        ldx #6
        stx DIRTY-WP
.column jsr BarColumn
        lda DIRTY
        bne .column
        rts

; ---- between levels --------------------------------------------------------------
        subroutine
Between lda PAGE+3
        lda #0
        sta hold
        sta AUDV0
        sta AUDV1
        sta SNDPOS-WP
        sta SNDPOS+1-WP
        ldx jackDead
        cpx #LEVELOVER
        beq .died
        cpx #FINISHED
        beq .finished
        cpx #RESTART
        beq .again
        jmp Title               ; power-on, or Select
.again  jmp NewGame

.died   ldx TEXT+11
        dex
        stx TEXT+11-WP
        bne PlayLevel
        lda #6
        sta DIRTY-WP
        ldy #SND_OVER
        jsr Interlude
        jmp Title

.finished
        lda #5
        ldx #6                  ; 500 points
        jsr AddScore
        ldy #SND_CLEAR
        jsr Interlude
        ldx LEVEL
        inx
        cpx #LEVELS
        bcc .level
        ldx LOOPS
        inx
        stx LOOPS-WP
        ldx #0
.level  stx LEVEL-WP
        txa
        and #3
        bne PlayLevel
        ldx TEXT+11             ; every fourth level: another life
        cpx #MAXLIVES
        bcs PlayLevel
        inx
        stx TEXT+11-WP

PlayLevel
        lda #0
        jsr Show                ; a whole frame's spare time for what follows
        ldx LEVEL
        jsr ShowLevel
        lda SWCHB               ; how fast are the guards?
        and #$40
        beq .easy
        lda #1
.easy   clc
        adc LOOPS
        cmp #5
        bcc .speed
        lda #4
.speed  tax
        lda RunSpeeds,x
        sta GRUN-WP
        lda ClimbSpeeds,x
        sta GCLIMB-WP
        ldx #SOON-OLDSTATE
        lda #0
.clear  sta OLDSTATE-WP,x
        dex
        bpl .clear
        lda #PULSESLOW
        sta PULSE-WP
        lda #SND_START
        sta SNDPOS-WP
        lda #SND_START2
        sta SNDPOS+1-WP
        rts

RunSpeeds   .byte 77,84,90,95,99        ; pixels a frame, in 256ths. Jack does 103
ClimbSpeeds .byte 230,250,255,255,255   ; scanlines a frame, in 256ths

; Plays tune Y over a black screen with the status bar
        subroutine
Interlude
        jsr Play
.frame  lda #0
        jsr Show
        lda SNDPOS
        bne .frame
        rts

        subroutine
Title   lda #1
        sta TITLE-WP
        jsr Show
.level  ldx START
        jsr ShowLevel
.wait   lda #1
        jsr Show
        lda INPT4               ; Fire pressed just now?
        eor #$FF
        and #$80
        tax
        eor fireOld
        stx fireOld
        and fireOld
        sta tmp
        jsr Pressed
        lsr
        bcs NewGame
        bne .select
        lda tmp
        beq .wait
NewGame lda #0
        sta TITLE-WP
        sta LOOPS-WP
        ldx #4
.score  sta TEXT+4-WP,x
        dex
        bpl .score
        lda #STARTLIVES
        sta TEXT+11-WP
        lda START
        sta LEVEL-WP
        jmp PlayLevel
.select lda START
        clc
        adc #4
        cmp #LEVELS
        bcc .set
        lda #0
.set    sta START-WP
        jmp .level

; One whole frame, in step with the game's own: A = 1 the title, A = 0 only the status bar.
; Returns below the picture with BOTTIME to spare.
        subroutine
Show    sta ptr+1
.last   lda INTIM
        bne .last
        lda #2
        sta WSYNC
        sta VSYNC
        sta WSYNC
        sta WSYNC
        lda #0
        sta WSYNC
        sta VSYNC
        lda #TOPTIME
        sta TIM64T
        inc frame
        lda frame
        lsr
        bcs .odd
        jsr SoundTick
        jmp .hole
.odd    jsr BarColumn
.hole   ldx #FULLROWS-12        ; a hole in the top course that keeps filling back in
        lda frame
        sec
        sbc #176
        bcc .open
        lsr
        lsr
        clc
        adc #FULLROWS-12+2
        tax
.open   stx ptr
        lda PAGE+0
.top    lda INTIM
        bne .top
        sta WSYNC
        sta VBLANK
        ldx #BLANKLINES
        lda ptr+1
        beq .bar
        jsr DrawTitle
        ldx #TITLEREST
.bar    sta WSYNC
        dex
        bne .bar
        jsr DrawBar
        lda #2
        sta VBLANK
        lda #BOTTIME
        sta TIM64T
        lda PAGE+3
        rts

        subroutine
DrawTitle
        ldx #26
.above  sta WSYNC
        dex
        bne .above
        jsr DrawLogo
        ldx #18
.gap    sta WSYNC
        dex
        bne .gap
        lda #$FF
        sta PF1
        ldx #FULLROWS-1
.line   sta WSYNC
        lda StrataCol,x         ; 4
        sta COLUPF              ; 7
        lda StrataPF2,x         ; 11
        cpx ptr                 ; 14
        bcc .full
        and #$F3
.full   sta PF2                 ; 21
        dex
        bpl .line
        sta WSYNC
        lda #0
        sta PF1
        sta PF2
        rts
